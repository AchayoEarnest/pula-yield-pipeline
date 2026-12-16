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


def test_reviewed_alias_is_used_and_labelled():
    result = geo.match_one("Kerala", "Quilon", polys(), {("kerala", "quilon"): geo.norm("Kollam")})
    assert result == {"shapeID": "2", "method": "alias"}


def test_split_district_is_left_unmatched():
    p = pd.DataFrame({"shapeID": ["9"], "shapeName": ["Warangal (U)"], "state": ["Telangana"]})
    p["skey"], p["dkey"] = p.state.map(geo.norm), p.shapeName.map(geo.norm)
    result = geo.match_one("Telangana", "Warangal", p, {})
    assert "shapeID" not in result and "split" in result["reason"]


def test_district_of_a_new_state_is_found_through_also_search():
    p = pd.DataFrame({"shapeID": ["7"], "shapeName": ["Kargil"], "state": ["Ladakh"]})
    p["skey"], p["dkey"] = p.state.map(geo.norm), p.shapeName.map(geo.norm)
    assert geo.match_one("Jammu And Kashmir", "Kargil", p, {})["shapeID"] == "7"


def test_alias_file_has_one_row_per_district():
    rows = pd.read_csv(geo.ALIASES, comment="#")
    assert not rows.duplicated(["state_name", "district_name"]).any()


def test_reviewed_alias_is_used_and_labelled():
    result = geo.match_one("Kerala", "Quilon", polys(), {("kerala", "quilon"): geo.norm("Kollam")})
    assert result == {"shapeID": "2", "method": "alias"}


def test_split_district_is_left_unmatched():
    p = pd.DataFrame({"shapeID": ["9"], "shapeName": ["Warangal (U)"], "state": ["Telangana"]})
    p["skey"], p["dkey"] = p.state.map(geo.norm), p.shapeName.map(geo.norm)
    result = geo.match_one("Telangana", "Warangal", p, {})
    assert "shapeID" not in result and "split" in result["reason"]


def test_district_of_a_new_state_is_found_through_also_search():
    p = pd.DataFrame({"shapeID": ["7"], "shapeName": ["Kargil"], "state": ["Ladakh"]})
    p["skey"], p["dkey"] = p.state.map(geo.norm), p.shapeName.map(geo.norm)
    assert geo.match_one("Jammu And Kashmir", "Kargil", p, {})["shapeID"] == "7"


def test_alias_file_has_one_row_per_district():
    rows = pd.read_csv(geo.ALIASES, comment="#")
    assert not rows.duplicated(["state_name", "district_name"]).any()


def test_every_failure_type_has_a_resolution():
    reasons = ["district was split into several polygons; matching one part would be wrong",
               "name exists only in another state (Ladakh)",
               "spelling differs too much to accept automatically (closest: X, 80)",
               "several polygons share this name",
               "no similar polygon: renamed, split, merged or a data-entry error"]
    answers = [geo.resolution(r) for r in reasons]
    assert len(set(answers)) == len(reasons) and all(answers)
