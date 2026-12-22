from subgen.audio import probe_tracks


def test_probe_tracks_count(multilang):
    assert len(probe_tracks(multilang)) == 6


def test_probe_tracks_indices(multilang):
    tracks = probe_tracks(multilang)
    assert [t.index for t in tracks] == [1, 2, 3, 4, 5, 6]
