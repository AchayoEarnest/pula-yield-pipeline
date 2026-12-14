from src import config


def test_paths_do_not_depend_on_current_directory():
    assert config.ROOT.is_absolute()
    assert (config.ROOT / "requirements.txt").exists()


def test_crop_csv_is_in_raw_folder():
    assert config.CROP_CSV.parent == config.RAW_DIR
