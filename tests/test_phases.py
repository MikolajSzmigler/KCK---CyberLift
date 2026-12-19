import pytest

from cybertrener.analysis.phases import PhaseThresholds, RepPhase, RepPhaseDetector


def run(detector: RepPhaseDetector, angles: list[float]):
    return [detector.update(angle) for angle in angles]


def test_full_repetition():
    detector = RepPhaseDetector()
    updates = run(detector, [175, 170, 145, 120, 95, 85, 90, 100, 130, 155, 165])
    phases = [u.phase for u in updates]
    assert phases[2] is RepPhase.DESCENT and updates[2].started
    assert phases[4] is RepPhase.BOTTOM
    assert phases[7] is RepPhase.ASCENT
    final = updates[-1]
    assert final.completed and final.reached_bottom
    assert final.min_angle == 85
    assert sum(u.started for u in updates) == 1
    assert sum(u.completed for u in updates) == 1


def test_shallow_repetition_is_completed_but_flagged():
    detector = RepPhaseDetector()
    final = run(detector, [175, 145, 125, 120, 130, 150, 165])[-1]
    assert final.completed
    assert not final.reached_bottom
    assert final.min_angle == 120


def test_jitter_around_start_threshold_yields_single_repetition():
    detector = RepPhaseDetector()
    updates = run(detector, [151, 149, 151, 149, 152, 149, 120, 90, 120, 150, 158, 161])
    assert sum(u.started for u in updates) == 1
    assert sum(u.completed for u in updates) == 1


def test_bounce_at_the_bottom_stays_one_repetition():
    detector = RepPhaseDetector()
    updates = run(detector, [170, 140, 95, 110, 125, 112, 96, 120, 150, 165])
    assert sum(u.completed for u in updates) == 1
    assert updates[-1].reached_bottom


def test_invalid_thresholds_are_rejected():
    with pytest.raises(ValueError):
        PhaseThresholds(top_deg=140, descent_deg=150)
