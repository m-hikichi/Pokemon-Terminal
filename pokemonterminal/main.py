#!/usr/bin/env python3.7
"""The main module that brings everything together."""

import filecmp
import os
import random
import sys
from pathlib import Path

from . import scripter, slideshow
from pokemonterminal.command_flags import parser
from pokemonterminal.filters import Filter
from pokemonterminal.platform import PlatformNamedEvent


def _select_forms(options):
    """絞り込み済みの特別画像を、指定した種の姿に限定する。"""
    query = options.id or options.name
    if not query or query not in Filter.DATABASE:
        if options.id:
            Filter.filtered_list = []
        return None  # -n の部分一致や、名前を省略した場合
    base = Filter.DATABASE.get_pokemon(query)
    if base.is_extra():
        Filter.filtered_list = [p for p in Filter.filtered_list if p is base]
        return base
    forms = [p for p in Filter.filtered_list if p.is_form_of(base)]
    # 2種類のうち一方が通常版と同じ画像なら、常にもう一方を選ぶ。
    if len(forms) == 2 and sum(p.is_form_of(base) for p in Filter.DATABASE.get_extra()) == 2:
        forms = [p for p in forms if not filecmp.cmp(p.get_path(), base.get_path(), shallow=False)]
    Filter.filtered_list = forms
    return base


def _next_form(base, options):
    folder = os.getenv('LOCALAPPDATA') or os.getenv('XDG_STATE_HOME') or Path.home() / '.local' / 'state'
    mode = 'mega' if options.mega else 'extra'
    display = 'wallpaper' if options.wallpaper else 'terminal'
    key = base.get_id() if base else 'all'
    state = Path(folder) / 'pokemon-terminal' / f'{display}-{mode}-{key}.txt'
    forms = Filter.filtered_list
    forms.sort(key=lambda p: p.get_name().replace('-mega-', '-mega'))
    count = options.mega or options.extras
    if count > 1:
        return forms[(count - 1) % len(forms)], state
    try:
        previous = state.read_text(encoding='utf-8').strip()
        index = [p.get_name() for p in forms].index(previous) + 1
    except (OSError, ValueError):
        index = 0
    return forms[index % len(forms)], state


def main(argv=None):
    """Entrance to the program."""
    Filter.filtered_list = Filter.POKEMON_LIST.copy()
    options = parser.parse_args(argv)
    base = None
    state = None
    if options.extras or options.mega:
        base = _select_forms(options)
        options.id = 0
    else:
        try:
            options.id = int(options.id)
        except ValueError:
            name = options.id.strip().lower()
            options.id = 0
            if Filter.DATABASE.pokemon_name_exists(name):
                name = Filter.DATABASE.get_pokemon_by_name(name).get_name()
            Filter.filtered_list = [p for p in Filter.filtered_list if p.get_name() == name]

        if options.id == 0:
            regular = [p for p in Filter.filtered_list if not p.is_extra()]
            if regular:
                Filter.filtered_list = regular

    size = len(Filter.filtered_list)
    if size == 0:
        if options.mega:
            print("条件に合うメガシンカの画像がありません。")
        elif options.extras:
            print("条件に合う特別画像がありません。")
        else:
            print("条件に合うポケモンがいません。")
        return

    if size > 1 and (base or options.mega or options.extras > 1):
        target, state = _next_form(base, options)
    elif options.id <= 0:
        target = random.choice(Filter.filtered_list)
    else:
        if Filter.DATABASE.pokemon_id_exists(options.id):
            if len(sys.argv) > 2:
                print("ID has been specified, ignoring all filters.")
            size = 1
            target = Filter.DATABASE.get_pokemon_by_id(options.id)
            Filter.filtered_list = [target]
        else:
            print(f"図鑑番号は1から{Filter.DATABASE.MAX_ID}の範囲で指定してください。")
            return

    if options.verbose or options.dry_run:
        display_name = Filter.DATABASE.display_name
        for pokemon in Filter.filtered_list:
            print(f"#{pokemon.get_id()} - {display_name(pokemon)}")
        print(f"候補{size}件から {display_name(target)} を選びました。")

    if options.dry_run:
        print("確認のみ。背景と壁紙は変更していません。")
        return

    event_name = "Pokemon-Terminal_Wallpaper" if options.wallpaper else "Pokemon-Terminal_Terminal"
    event_exists = PlatformNamedEvent.exists(event_name)

    if options.clear:
        if event_exists:
            slideshow.stop(event_name)
        if not options.wallpaper:
            scripter.clear_terminal()
        return

    if options.slideshow is not None and options.id <= 0 and size > 1:
        if options.slideshow <= 0:
            print("Time has to be greater than 0. You can use decimal values.")
            return
        if event_exists:
            print("One or more slideshows is already running.\n")
            while True:
                print("[S]top the previous slideshow(s) / ", end='')
                if not options.wallpaper:
                    print("[I]gnore and continue / ", end='')
                print("[A]bort")
                inp = input("Pick one: ").lower()
                if inp == 's':
                    slideshow.stop(event_name)
                    break
                elif inp == 'i' and not options.wallpaper:
                    break
                elif inp == 'a':
                    return
                else:
                    print("Not a valid option!\n")
        target_func = scripter.change_wallpaper if options.wallpaper else scripter.change_terminal
        print(f"Starting slideshow with {len(Filter.filtered_list)} Pokemons and a delay of {options.slideshow} minutes.")
        pid = slideshow.start(Filter.filtered_list, options.slideshow, target_func, event_name)
        print(f"Forked process to background with PID {pid}.")
        print("You can stop it with 'pokemon {}'.".format('-c -w' if options.wallpaper else '-c'))
        return

    if options.wallpaper:
        scripter.change_wallpaper(target.get_path())
    else:
        scripter.change_terminal(target.get_path())

    if state is not None:
        try:
            state.parent.mkdir(parents=True, exist_ok=True)
            state.write_text(target.get_name(), encoding='utf-8')
        except OSError as error:
            print(f"表示した姿を記録できませんでした。{error}", file=sys.stderr)


if __name__ == "__main__":
    # Entrance to the program.
    main(sys.argv[1:])
