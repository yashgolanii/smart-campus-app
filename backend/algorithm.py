from typing import List
from sqlalchemy.orm import Session
import models
import schemas
from thefuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from PIL import Image
import imagehash
import os

def apply_hard_filters(reference_item: models.Item, candidate_items: List[models.Item]) -> List[models.Item]:
    filtered = []
    for item in candidate_items:
        if item.item_type == reference_item.item_type:
            continue
        if reference_item.category.lower() != item.category.lower():
            continue
        filtered.append(item)
    return filtered

def calculate_fuzzy_score(reference: models.Item, candidate: models.Item) -> float:
    loc_score = fuzz.token_set_ratio(reference.location_keyword, candidate.location_keyword)
    color_score = fuzz.token_set_ratio(reference.color, candidate.color)
    return (loc_score * 0.5 + color_score * 0.5) / 100.0

def calculate_semantic_similarity(reference_text: str, candidate_texts: List[str]) -> List[float]:
    if not candidate_texts:
        return []
    vectorizer = TfidfVectorizer(stop_words='english')
    all_texts = [reference_text] + candidate_texts
    try:
        tfidf_matrix = vectorizer.fit_transform(all_texts)
        reference_vector = tfidf_matrix[0:1]
        candidate_vectors = tfidf_matrix[1:]
        similarities = cosine_similarity(reference_vector, candidate_vectors)
        return similarities[0].tolist()
    except ValueError:
        return [0.0] * len(candidate_texts)

def calculate_vision_score(image1_filename: str, image2_filename: str) -> float:
    if not image1_filename or not image2_filename:
        return -1.0 # Signal that one is missing
    
    path1 = os.path.join("uploads", image1_filename)
    path2 = os.path.join("uploads", image2_filename)
    
    if not os.path.exists(path1) or not os.path.exists(path2):
        return -1.0
        
    try:
        hash1 = imagehash.phash(Image.open(path1))
        hash2 = imagehash.phash(Image.open(path2))
        
        # Imagehash difference is exactly the hamming distance. Max is 64.
        diff = hash1 - hash2
        # Max reasonable diff for similar images is around 40
        max_diff = 40.0
        similarity = max(0.0, (max_diff - diff) / max_diff)
        return similarity
    except Exception as e:
        print("Vision error:", e)
        return -1.0

def get_matches(item: models.Item, db: Session) -> List[schemas.MatchResult]:
    all_items = db.query(models.Item).filter(models.Item.id != item.id).all()
    candidates = apply_hard_filters(item, all_items)
    
    if not candidates:
        return []

    fuzzy_scores = [calculate_fuzzy_score(item, c) for c in candidates]
    
    reference_text = f"{item.title} {item.description}"
    candidate_texts = [f"{c.title} {c.description}" for c in candidates]
    semantic_scores = calculate_semantic_similarity(reference_text, candidate_texts)
    
    results = []
    for i, candidate in enumerate(candidates):
        fuzzy_s = fuzzy_scores[i]
        semantic_s = semantic_scores[i]
        
        nlp_score = (fuzzy_s * 0.4) + (semantic_s * 0.6)
        
        vision_s = calculate_vision_score(item.image_filename, candidate.image_filename)
        
        reasons = []
        if vision_s >= 0:
            # Both images were present, cumulative average of vision + NLP
            confidence_score = (nlp_score * 0.5) + (vision_s * 0.5)
            if vision_s > 0.6: reasons.append("Strong visible image match via pHash!")
            elif vision_s > 0.3: reasons.append("Partial visible image match.")
        else:
            # Fallback to pure NLP if no images are available.
            confidence_score = nlp_score
            reasons.append("Image missing from one or both; relied solely on NLP matching.")
            
        if fuzzy_s > 0.8: reasons.append("Strong match on Color/Location")
        if semantic_s > 0.7: reasons.append("Strong description similarity")
        elif semantic_s > 0.4: reasons.append("Partial description similarity")
            
        # The new strict threshold is > 50%
        if confidence_score > 0.5:
            match = schemas.MatchResult(
                item=schemas.ItemOut.model_validate(candidate),
                confidence_score=round(confidence_score * 100, 2),
                match_reasons=reasons
            )
            results.append(match)
            
    results.sort(key=lambda x: x.confidence_score, reverse=True)
    return results
