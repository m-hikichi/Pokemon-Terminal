from argparse import Action
from pokemonterminal.database import Database, Pokemon


class Filter(Action):
    DATABASE = Database()
    POKEMON_LIST = DATABASE.get_all()
    filtered_list = [p for p in POKEMON_LIST]
    FILTERS = []
    EXAMPLE_VAL = None

    def matches(self, pokemon, value):
        raise NotImplementedError

    def __init_subclass__(cls, **kwargs):
        Filter.FILTERS.append(cls)

    def __call__(self, parser, namespace, value, option_string=None):
        if self.nargs == 0:
            value = (getattr(namespace, self.dest) or 0) + 1
        setattr(namespace, self.dest, value)
        Filter.filtered_list = [pkmn for pkmn in Filter.filtered_list
                                if self.matches(pkmn, value)]


class NameFilter(Filter):
    EXAMPLE_VAL = 'bulb'

    def matches(self, pokemon: Pokemon, value: str):
        # Keep legacy substring behavior for Latin names.
        if value.isascii():
            return value in pokemon.get_name()
        if Filter.DATABASE.pokemon_name_exists(value):
            base = Filter.DATABASE.get_pokemon_by_name(value)
            return pokemon.get_name() == base.get_name() or pokemon.is_form_of(base)
        return False


class RegionFilter(Filter):
    EXAMPLE_VAL = ['kanto']

    def matches(self, pokemon: Pokemon, value: list):
        return pokemon.get_region() in value


class LightFilter(Filter):
    EXAMPLE_VAL = 0.7

    def matches(self, pokemon: Pokemon, value: float):
        return pokemon.get_dark_threshold() > value


class DarkFilter(Filter):
    EXAMPLE_VAL = 0.4

    def matches(self, pokemon: Pokemon, value: float):
        return pokemon.get_dark_threshold() < value


class TypeFilter(Filter):
    EXAMPLE_VAL = ['water']

    def matches(self, pokemon: Pokemon, value: list):
        return pokemon.get_pkmn_type() in value or \
            pokemon.get_pkmn_type_secondary() in value


class NonExtrasFilter(Filter):
    def matches(self, pokemon: Pokemon, value):
        return not pokemon.is_extra()


class ExtrasFilter(Filter):
    def matches(self, pokemon: Pokemon, value):
        return pokemon.is_extra()


class MegaFilter(Filter):
    def matches(self, pokemon: Pokemon, value):
        return pokemon.is_mega()
