#!/usr/bin/env python3

# To run the tests, use: python3 -m pytest --capture=sys

from pathlib import Path

import pytest

from pokemonterminal import main as cli
from pokemonterminal.database import Database, Pokemon
from pokemonterminal.filters import Filter, RegionFilter, NonExtrasFilter
from pokemonterminal.main import main
from tests.test_utils import region_dict
import random

db = Database()


def broken_test_no_args(capsys):
    """ FIXME: Now the the main file accepts zero arguments """
    main([__file__])
    out, err = capsys.readouterr()
    assert out.startswith("No command line arguments specified.")


def broken_test_three_args(capsys):
    """ FIXME: Now the main file accepts way more then 3 arguments """
    main([__file__, 1, 2, 3])
    out, err = capsys.readouterr()
    assert out.startswith("Invalid number of arguments.")


def broken_test_two_letters(capsys):
    """ FIXME: The search argorhytm is now bultin the name filter """
    main([__file__, 'bu'])
    out, err = capsys.readouterr()
    assert 'Butterfree' in out
    # prefix search only
    main([__file__, 'ut'])
    out, err = capsys.readouterr()
    assert 'butterfree' not in out.lower()


def test_default_wallpapers():
    main(['-dr'])
    assert len(Filter.filtered_list) == Database.MAX_ID
    assert all(not p.is_extra() for p in Filter.filtered_list)
    main(['-r', 'kanto', '-dr'])
    assert len(Filter.filtered_list) == len(db.get_kanto())
    extra = db.get_extra()[0]
    main([extra.get_name(), '-dr'])
    assert [p.get_path() for p in Filter.filtered_list] == [extra.get_path()]


def test_extra(capsys):
    main(['-e', '-dr'])
    # TODO: Assertion based on number of files on ./Extras
    assert str(random.choice(Filter.filtered_list)).startswith('---')


def test_extra_form_types():
    for element in Database.POKEMON_TYPES:
        main(['-e', '-n', 'arceus-', '-t', element, '-dr'])
        assert [p.get_name() for p in Filter.filtered_list] == ['arceus-' + element]
    main(['-e', '-t', 'fighting', '-n', 'mewtwo', '-dr'])
    assert [p.get_name() for p in Filter.filtered_list] == ['mewtwo-megax']
    for species in ('shellos', 'gastrodon'):
        for coast in ('east', 'west'):
            name = f'{species}-{coast}'
            main([name, '-dr'])
            assert [p.get_name() for p in Filter.filtered_list] == [name]


@pytest.fixture
def shown(monkeypatch, tmp_path):
    paths = []
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.setattr(cli.PlatformNamedEvent, "exists", lambda name: False)
    monkeypatch.setattr(cli.scripter, "change_terminal", paths.append)
    monkeypatch.setattr(cli.scripter, "change_wallpaper", paths.append)
    return paths


def test_japanese_form_preview(shown, capsys):
    for args, label in ((['カラナクシ', '-e'], 'カラナクシ（ひがしのうみ）'),
                        (['アルセウス', '-e', '-t', 'ほのお'], 'アルセウス（ほのおタイプ）'),
                        (['ミュウツー', '-mm'], 'メガミュウツーY')):
        main([*args, '-dr'])
        assert any(label in line and '選びました' in line for line in capsys.readouterr().out.splitlines())
    assert not shown


def test_alolan_forms_and_cherrim(shown, capsys):
    for base, alternate, image, types in (
        ('ニャース', 'アローラニャース', 'meowth-alola', ('あく',)),
        ('ガラガラ', 'アローラガラガラ', 'marowak-alola', ('ほのお', 'ゴースト')),
        ('チェリム', 'チェリム（ポジフォルム）', 'cherrim-sunshine', ('くさ',)),
    ):
        original = db.get_pokemon(base)
        main([base])
        assert Path(shown[-1]).stem == original.get_id()
        main([alternate])
        assert Path(shown[-1]).stem == image
        for args in ([base, '-e'], [original.get_id(), '--extras'], ['-n', base, '-e']):
            main(args)
            assert Path(shown[-1]).stem == image
        for t in types:
            main([base, '-e', '-t', t, '-dr'])
            assert [p.get_name() for p in Filter.filtered_list] == [image]
    assert 'チェリム（ポジフォルム）' in capsys.readouterr().out
    main(['-r', 'alola', '-e', '-dr'])
    assert sum(p.get_name().endswith('-alola') for p in Filter.filtered_list) == 18
    main(['アローラニャース', '-ne', '-dr'])
    assert not Filter.filtered_list


def test_unown_alphabet(shown):
    letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for letter in letters:
        main(['アンノーン' + letter])
        assert Path(shown[-1]).stem == 'unown-' + letter.lower()
    main(['アンノーンＺ'])
    assert Path(shown[-1]).stem == 'unown-z'
    for suffix in [*letters.lower(), 'exclamation', 'question', 'a']:
        main(['アンノーン', '-e'])
        assert Path(shown[-1]).stem == 'unown-' + suffix


def test_japanese_extra_names_and_new_megas(shown):
    for form in db.get_extra():
        japanese = db.display_name(form).split(' [')[0]
        assert db.get_pokemon(japanese) is form
    for args, form in ((['リザードン', '-m'], 'charizard-megax'),
                       (['リザードン', '--mega'], 'charizard-megay'),
                       (['シルヴァディ', '-e', '-t', 'みず'], 'silvally-water'),
                       (['ルガルガン（たそがれのすがた）'], 'lycanroc-dusk')):
        main(args)
        assert Path(shown[-1]).stem == form


def test_alternate_coast(shown):
    for name, number, species in (('カラナクシ', '422', 'shellos'), ('トリトドン', '423', 'gastrodon')):
        main([name])
        assert Path(shown[-1]).stem == number
        for args in ([name, '-e'], ['-e', name], ['-n', name, '--extras'], [number, '-e']):
            main(args)
            assert Path(shown[-1]).stem == species + '-east'


def test_arceus_cycle(shown):
    for _ in range(19):
        main(['アルセウス', '-e'])
    assert {Path(p).stem for p in shown[:18]} == {'arceus-' + t for t in Database.POKEMON_TYPES}
    assert shown[-1] == shown[0]
    for label, element in (('ほのお', 'fire'), ('ドラゴン', 'dragon'), ('フェアリー', 'fairy')):
        main(['アルセウス', '-e', '-t', label])
        assert Path(shown[-1]).stem == 'arceus-' + element


def test_mega_cycle(shown, capsys):
    main(['ミュウツー', '-m'])
    main(['ミュウツー', '--mega', '-dr'])
    main(['ミュウツー', '-m', '-w'])
    main(['ミュウツー', '--mega'])
    main(['150', '-m'])
    main(['ミュウツー', '-mm'])
    main(['ミュウツー', '--mega', '--mega'])
    main(['ピカチュウ', '-m'])
    assert [Path(p).stem for p in shown] == ['mewtwo-mega' + x for x in 'xxyxyy']
    assert 'メガシンカの画像がありません' in capsys.readouterr().out


def test_failed_change_preserves_turn(shown, monkeypatch):
    def fail(path):
        raise OSError("test")

    with monkeypatch.context() as patch:
        patch.setattr(cli.scripter, 'change_terminal', fail)
        with pytest.raises(OSError):
            main(['ミュウツー', '--mega'])
    main(['ミュウツー', '-m'])
    assert Path(shown[-1]).stem == 'mewtwo-megax'


def test_mega_with_third_form(shown, monkeypatch):
    z = Pokemon(None, 'mewtwo-megaz', 'kanto', 'mewtwo-megaz.jpg', 'psychic', '', 0.5)
    monkeypatch.setattr(Filter, 'POKEMON_LIST', [z] + Filter.POKEMON_LIST)
    for _ in range(4):
        main(['ミュウツー', '--mega'])
    assert [Path(p).stem for p in shown] == ['mewtwo-mega' + x for x in 'xyzx']


def test_alola_selection(shown):
    main(['-r', 'alola', '-dr'])
    assert [int(p.get_id()) for p in Filter.filtered_list] == list(range(722, 810))
    assert all(Path(p.get_path()).is_file() for p in Filter.filtered_list)
    main(['-r', 'alola', '-t', 'ひこう', '-dr'])
    assert 'rowlet' in {p.get_name() for p in Filter.filtered_list}
    for query, number in [('フーパ', 720), ('ボルケニオン', 721), ('モクロー', 722),
                          ('mimikyu', 778), ('カプ・コケコ', 785), ('メルメタル', 809), ('809', 809)]:
        main([query])
        assert Path(shown[-1]).name == f'{number}.jpg'


def test_id_after_last_species_does_not_select_extra(shown, capsys):
    main([str(Database.MAX_ID + 1)])
    assert not shown
    assert str(Database.MAX_ID) in capsys.readouterr().out


def test_region_names(capsys):
    try:
        main(['-r', 'wrong_region', '-dr'])
    except SystemExit:
        pass  # It's supposed to crash.
    err: str = capsys.readouterr()[1].strip()
    # Python 3.12 dropped the quotes around the choices in this message, so
    # assert on the content rather than on argparse's exact wording.
    assert 'invalid choice' in err
    assert all(region in err for region in Database.REGIONS)


def test_all(capsys):
    main(['-dr', '-ne'])
    out = capsys.readouterr()[0]
    for region_info in region_dict.values():
        assert (region_info.first or '') in out  # convert None --> ''
        assert (region_info.last or '') in out   # convert None --> ''


def test_japanese_exact_name(capsys):
    main(['ピカチュウ', '-dr'])
    out = capsys.readouterr()[0]
    assert 'Pikachu' in out


def test_region(capsys):
    regFilter = RegionFilter(None, None)
    noExtras = NonExtrasFilter(None, None)
    # matrix test of first pokemon name and last pokemon name from all regions
    for name, region_info in region_dict.items():
        filtered = [p for p in Filter.POKEMON_LIST
                    if regFilter.matches(p, name)
                    and noExtras.matches(p, None)]
        assert len(filtered) == region_info.size
        assert random.choice(filtered).get_region() == name
        assert filtered[0].get_id() == ('%03d' % (region_info.start))
        assert filtered[-1].get_id() == ('%03d' % (region_info.end))
        assert filtered[0].get_name() == region_info.first.lower()
        assert filtered[-1].get_name() == region_info.last.lower()


if __name__ == '__main__':
    # Test runner: Runs all functions whose name begins with `test_`
    # locals() changes when trying to do this without the list comprehension!!!
    name_funcs = [(n, f) for n, f in locals().items() if n.startswith('test_')]
    for name, func in name_funcs:
        if callable(func):
            func()
        else:
            print(name + ' is not callable()!')
