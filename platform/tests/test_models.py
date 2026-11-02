from __future__ import annotations

import pytest

from apps.builds.models import Build
from apps.catalog.models import Game, Platform, Project
from apps.strings.models import StringRecord, StringTable


@pytest.mark.django_db
def test_game_project_and_string_key_chain() -> None:
    snes = Platform.objects.create(name="Super Famicom", family=Platform.Family.CONSOLE, maker="Nintendo")
    game = Game.objects.create(
        title="Uncharted Waters: New Horizons",
        platform=snes,
        region="JP",
        engine_type=Game.EngineType.NATIVE_65816,
        map_mode=Game.MapMode.LOROM,
    )
    Project.objects.create(game=game, weblate_project_slug="uwnh-snes")
    table = StringTable.objects.create(game=game, name="officers", base_offset=0x40, record_size=6, count=4)
    record = StringRecord.objects.create(
        string_table=table,
        index=0,
        field="name",
        source_text="LEON",
        key="snes.uwnh.officers.0000.name",
    )
    Build.objects.create(game=game, status=Build.Status.SUCCESS)

    assert game.project.weblate_project_slug == "uwnh-snes"
    assert record.key == "snes.uwnh.officers.0000.name"
    assert game.builds.count() == 1


@pytest.mark.django_db
def test_string_key_is_unique() -> None:
    from django.db import IntegrityError

    snes = Platform.objects.create(name="SFC", family=Platform.Family.CONSOLE)
    game = Game.objects.create(title="G", platform=snes, engine_type=Game.EngineType.BYTECODE_VM)
    table = StringTable.objects.create(game=game, name="ui", base_offset=0, record_size=4, count=1)
    StringRecord.objects.create(string_table=table, index=0, field="text", key="dup.key")
    table2 = StringTable.objects.create(game=game, name="events", base_offset=0, record_size=4, count=1)
    with pytest.raises(IntegrityError):
        StringRecord.objects.create(string_table=table2, index=0, field="text", key="dup.key")
