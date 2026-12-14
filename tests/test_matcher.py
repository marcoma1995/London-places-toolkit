from placesmith.matcher import best_match, dedupe, normalise, similarity


def test_normalise_strips_accents_punctuation_and_stopwords():
    assert normalise("Café de Flore!") == "de flore"
    assert normalise("Smith & Sons") == "smith and sons"
    assert normalise("The Corner Kitchen") == "corner"


def test_normalise_empty():
    assert normalise("") == ""


def test_similarity_identical_after_normalisation():
    assert similarity("Dishoom Carnaby", "dishoom carnaby") == 100.0


def test_similarity_unrelated_is_low():
    assert similarity("Sushi Bar", "Pizza Palace") < 50.0


def test_best_match_picks_closest_and_flags_threshold():
    candidates = ["Barrafina Dean Street", "Barrafina Drury Lane", "Dishoom Carnaby"]
    result = best_match("Barrafina Dean St", candidates, threshold=70.0)
    assert result.candidate == "Barrafina Dean Street"
    assert result.matched is True


def test_best_match_below_threshold_is_not_matched():
    result = best_match("Totally Different Place", ["Sushi Bar"], threshold=85.0)
    assert result.matched is False


def test_best_match_empty_candidates():
    result = best_match("Anything", [])
    assert result.candidate is None
    assert result.matched is False


def test_dedupe_removes_near_duplicates():
    names = ["Cafe Rouge", "Café Rouge", "Sushi Bar", "sushi bar"]
    assert dedupe(names) == ["Cafe Rouge", "Sushi Bar"]
