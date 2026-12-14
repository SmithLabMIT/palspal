import pytest

from palspal.inputter import PFCFile, RFCFile


@pytest.fixture(params=[RFCFile, PFCFile], ids=["rfc", "pfc"])
def file_type(request):
    return request.param


@pytest.mark.parametrize(
    "record, fineness",
    [
        pytest.param("1010", None, id="omitted"),
        pytest.param("1010 0", 0, id="explicit-zero"),
        pytest.param("1010 32", 32, id="explicit-default"),
        pytest.param("1010 64", 64, id="space-separated"),
        pytest.param("1010\t128 # Integration fineness", 128, id="tab-and-comment"),
        pytest.param("1010\n64", 64, id="separate-line"),
        pytest.param("101064", 64, id="attached-to-flags"),
    ],
)
def test_read_output_options(tmp_path, file_type, record, fineness):
    path = tmp_path / "input.txt"
    file_type().write(path)
    lines = path.read_text().splitlines()
    lines[1] = record
    path.write_text("\n".join(lines) + "\n")

    loaded = file_type.read(path)

    assert loaded.log_normal_fineness == fineness
    assert (loaded.echo, loaded.iteration, loaded.resid_plot, loaded.corr_matrix) == (1, 0, 1, 0)


@pytest.mark.parametrize("fineness", [None, 0, 32, 64])
def test_fineness_survives_read_write(tmp_path, file_type, fineness):
    path = tmp_path / "input.txt"
    original = file_type()
    original.echo = 1
    original.resid_plot = 1
    original.log_normal_fineness = fineness

    original.write(path)
    loaded = file_type.read(path)

    assert loaded.log_normal_fineness == fineness
    loaded.timescale = 0.006144
    loaded.write()
    reloaded = file_type.read(path)
    assert reloaded.log_normal_fineness == fineness
    assert path.read_text().splitlines()[1] == (
        "1010" if fineness is None else f"1010 {fineness}"
    )


@pytest.mark.parametrize("inspec", ["1", "1.0"])
def test_read_embedded_spectrum_raises_clear_error(tmp_path, file_type, inspec):
    path = tmp_path / "input.txt"
    file_type().write(path)
    lines = path.read_text().splitlines()
    block_3 = next(i for i, line in enumerate(lines) if "DATA BLOCK 3:" in line)
    lines[block_3 - 1] = inspec
    path.write_text("\n".join(lines) + "\n")

    with pytest.raises(NotImplementedError, match="Only separate spectrum files.*inspec=0"):
        file_type.read(path)


@pytest.mark.parametrize("inspec", [1, "1", 1.0])
@pytest.mark.parametrize("existing", [False, True], ids=["new-file", "existing-file"])
def test_write_embedded_spectrum_leaves_destination_untouched(tmp_path, file_type, inspec, existing):
    path = tmp_path / "output.txt"
    if existing:
        path.write_text("Existing file contents\n")
    original = file_type()
    original.inspec = inspec

    with pytest.raises(NotImplementedError, match="Only separate spectrum files.*inspec=0"):
        original.write(path)

    assert original.path is None
    if existing:
        assert path.read_text() == "Existing file contents\n"
    else:
        assert not path.exists()
