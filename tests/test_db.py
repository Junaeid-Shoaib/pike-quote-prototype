from backend import db


def test_database_builds(tmp_path):
    db_path = tmp_path / "test.db"

    db.build_database(db_path)

    assert db_path.exists()


def test_database_can_be_built_twice(tmp_path):
    db_path = tmp_path / "test.db"

    db.build_database(db_path)
    db.build_database(db_path)

    assert len(db.get_material_costs(db_path)) == 3


def test_options_include_cotton_velvet_in_navy(tmp_path):
    db_path = tmp_path / "test.db"
    db.build_database(db_path)

    options = db.get_options(db_path)

    velvet = options["materials"][0]
    assert velvet["name"] == "Cotton velvet"
    assert "Navy" in velvet["colours"]


def test_margin_is_30_percent(tmp_path):
    db_path = tmp_path / "test.db"
    db.build_database(db_path)

    settings = db.get_settings(db_path)

    assert settings["margin"] == 0.30


def test_options_do_not_show_the_margin(tmp_path):
    db_path = tmp_path / "test.db"
    db.build_database(db_path)

    options = db.get_options(db_path)

    # These options are sent to the frontend, so only rule limits belong here.
    assert options["limits"] == {
        "min_swatches_per_book": 1,
        "max_swatches_per_book": 20,
        "min_books": 10,
        "max_books": 5000,
    }
