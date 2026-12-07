"""Property-based tests with Hypothesis."""

from hypothesis import given, strategies as st

from pointing_lab.effective import effective_id, trial_geometry
from pointing_lab.fitts import fitts_id, predict_mt


@given(
    st.floats(min_value=0.1, max_value=1000),
    st.floats(min_value=0.1, max_value=1000),
)
def test_shannon_id_positive(a: float, w: float) -> None:
    assert fitts_id(a, w, "shannon") > 0


@given(
    st.floats(min_value=0.1, max_value=1000),
    st.floats(min_value=0.1, max_value=1000),
)
def test_shannon_greater_than_welford(a: float, w: float) -> None:
    assert fitts_id(a, w, "shannon") > fitts_id(a, w, "welford")


@given(
    st.floats(min_value=0.1, max_value=1000),
    st.floats(min_value=0.1, max_value=1000),
    st.floats(min_value=0.0, max_value=10),
)
def test_predict_mt_linear(a: float, w: float, b: float) -> None:
    id1 = fitts_id(a, w, "shannon")
    id2 = fitts_id(a * 2, w, "shannon")
    mt1 = predict_mt(0.2, b, id1)
    mt2 = predict_mt(0.2, b, id2)
    assert mt2 > mt1


@given(
    st.floats(min_value=-100, max_value=100),
    st.floats(min_value=-100, max_value=100),
)
def test_geometry_translation_invariant(dx: float, dy: float) -> None:
    g1 = trial_geometry((0, 0), (30, 40), (33, 44))
    g2 = trial_geometry((dx, dy), (30 + dx, 40 + dy), (33 + dx, 44 + dy))
    assert g1 is not None and g2 is not None
    assert abs(g1["a"] - g2["a"]) < 1e-9
    assert abs(g1["dx"] - g2["dx"]) < 1e-9


@given(st.floats(min_value=0.1, max_value=1000))
def test_effective_id_scale_invariant(scale: float) -> None:
    de = 28.931 * scale
    we = 4.133 * scale
    id1 = effective_id(28.931, 4.133)
    id2 = effective_id(de, we)
    assert id1 is not None and id2 is not None
    assert abs(id1 - id2) < 1e-9
