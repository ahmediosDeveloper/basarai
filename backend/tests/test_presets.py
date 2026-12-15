from datetime import datetime, timezone

from app.services.presets import (
    MODEL_FOR_PROVIDER,
    PLATFORM_PRESETS,
    PRESET_TO_ASPECT_RATIO,
    build_download_filename,
    sanitize_brand_name,
)


def test_presets_has_exactly_13_entries():
    assert len(PLATFORM_PRESETS) == 13


def test_presets_dimensions_within_db_bounds():
    for key, (w, h, _label) in PLATFORM_PRESETS.items():
        assert 256 <= w <= 4096, f"{key} width out of range"
        assert 256 <= h <= 4096, f"{key} height out of range"


def test_every_preset_has_an_aspect_ratio():
    assert set(PLATFORM_PRESETS.keys()) == set(PRESET_TO_ASPECT_RATIO.keys())


def test_aspect_ratios_are_from_supported_set():
    supported = {"1:1", "9:16", "16:9"}
    for ratio in PRESET_TO_ASPECT_RATIO.values():
        assert ratio in supported


def test_model_for_provider():
    assert MODEL_FOR_PROVIDER == {
        "openai": "gpt-image-2",
        "gemini": "gemini-3-pro-image-preview",
    }


def test_sanitize_brand_name_simple():
    assert sanitize_brand_name("My Brand!") == "my-brand"


def test_sanitize_brand_name_keeps_arabic():
    assert sanitize_brand_name("متجر نجدي") == "متجر-نجدي"


def test_sanitize_brand_name_keeps_arabic_with_diacritics():
    # Tashkeel marks stay attached to their letters, not split into hyphens.
    assert sanitize_brand_name("مَتْجَر") == "مَتْجَر"


def test_sanitize_brand_name_keeps_other_scripts():
    assert sanitize_brand_name("日本語") == "日本語"


def test_sanitize_brand_name_mixed_arabic_and_english():
    assert sanitize_brand_name("Basar بصر!") == "basar-بصر"


def test_sanitize_brand_name_strips_filename_unsafe_chars():
    assert sanitize_brand_name('a/b\\c:d*e?"<>|') == "a-b-c-d-e"


def test_sanitize_brand_name_drops_bidi_control_chars():
    # U+202E (right-to-left override) could disguise the file extension.
    assert sanitize_brand_name("evil\u202egnp.exe") == "evil-gnp-exe"


def test_sanitize_brand_name_only_punctuation_fallback():
    assert sanitize_brand_name("!!!---...") == "brand"


def test_sanitize_brand_name_truncation_at_40():
    raw = "A very long brand name with many many many words to test truncation"
    result = sanitize_brand_name(raw)
    assert len(result) <= 40
    assert not result.endswith("-")


def test_sanitize_brand_name_collapses_hyphens():
    assert sanitize_brand_name("foo  !! bar") == "foo-bar"


def test_build_download_filename_example_from_spec():
    dt = datetime(2026, 4, 11, 14, 30, 52, tzinfo=timezone.utc)
    result = build_download_filename("My Brand!", "instagram_post", dt)
    assert result == "my-brand-instagram_post-20260411-143052.png"


def test_build_download_filename_converts_to_utc():
    from datetime import timedelta, timezone as tz
    eastern = tz(timedelta(hours=-4))
    dt = datetime(2026, 4, 11, 10, 30, 52, tzinfo=eastern)
    result = build_download_filename("My Brand!", "instagram_post", dt)
    assert result == "my-brand-instagram_post-20260411-143052.png"
