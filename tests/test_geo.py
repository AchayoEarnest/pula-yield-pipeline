import pandas as pd

from src import geo


def polys():
    p = pd.DataFrame({"shapeID": ["1", "2", "3"],
                      "shapeName": ["Ahmadābād", "Kollam", "Pune"],
                      "state": ["Gujarāt", "Kerala", "Maharashtra"]})
    p["skey"], p["dkey"] = p.state.map(geo.norm), p.shapeName.map(geo.norm)
    return p


def test_norm_ignores_accents_case_and_punctuation():
    assert geo.norm("Ahmadābād") == geo.norm("AHMADABAD")
    assert geo.norm("Jammu & Kashmir") == geo.norm("Jammu and Kashmir")


def test_exact_match_ignores_accents():
    assert geo.match_one("Gujarat", "Ahmadabad", polys()) == {"shapeID": "1", "method": "exact"}


def test_close_spelling_is_matched_by_fuzzy():
    assert geo.match_one("Gujarat", "Ahmedabad", polys())["method"] == "fuzzy"


def test_name_in_another_state_is_not_matched():
    result = geo.match_one("Gujarat", "Kollam", polys())
    assert "shapeID" not in result and "another state" in result["reason"]


def test_unrelated_name_is_unmatched_with_a_reason():
    assert "shapeID" not in geo.match_one("Kerala", "Zzzzz", polys())
