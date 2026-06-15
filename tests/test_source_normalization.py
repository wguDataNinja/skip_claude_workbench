from skip_workbench.knowledge import normalize_source_label


def test_source_normalization_preserves_generic_imap() -> None:
    assert normalize_source_label("generic-imap") == "generic-imap"


def test_source_normalization_maps_known_sources() -> None:
    assert normalize_source_label("yahoo-imap") == "yahoo"
    assert normalize_source_label("yahoo") == "yahoo"
    assert normalize_source_label("keyes_m365") == "keyes_m365"
    assert normalize_source_label("keyes_pst") == "keyes_pst"
    assert normalize_source_label("outlook_export") == "outlook_export"
    assert normalize_source_label("something-else") == "unknown"
