"""This files the loading of the pokemon database and the pokemon object"""

import os
import random
import unicodedata


class Pokemon:
    """Class to represent pokemons"""
    # ID is stored as a string because it must maintain "003" format, not "3".
    __id = ""
    __name = ""
    __region = ""
    __path = ""  # The location of the image.
    __pkmn_type = ""
    __pkmn_type_secondary = ""
    __dark_threshold = 0.5

    def __init__(self, identifier, name, region, path, pkmn_type,
                 pkmn_type_secondary, dark_threshold):
        self.__id = identifier
        self.__name = name
        self.__region = region
        self.__path = path
        self.__dark_threshold = float(dark_threshold)
        self.__pkmn_type = pkmn_type
        self.__pkmn_type_secondary = pkmn_type_secondary

    def get_id(self):
        # Pokemon from folder 'Extra' have no ID.
        return self.__id or "---"

    def get_name(self):
        return self.__name

    def get_region(self):
        return self.__region

    def get_path(self):
        return self.__path

    def get_pkmn_type(self):
        return self.__pkmn_type

    def get_pkmn_type_secondary(self):
        return self.__pkmn_type_secondary

    def get_dark_threshold(self):
        return self.__dark_threshold

    def is_extra(self):
        return self.__id is None

    def is_mega(self):
        return self.is_extra() and self.get_name().endswith(
            ('-mega', '-megax', '-megay', '-megaz', '-mega-x', '-mega-y', '-mega-z'))

    def form_order(self):
        if not self.is_extra():
            return ()  # Keep the numbered entries in their original order.
        species, _, form = self.get_name().replace('-mega-', '-mega').partition('-')
        # Show Unown's punctuation marks after A–Z.
        return species, species == 'unown' and len(form) > 1, form

    def is_form_of(self, base):
        return self.is_extra() and self.get_name().startswith(base.get_name() + '-')

    def __str__(self):
        name = self.get_name().title()
        return self.get_id() + " " + name + " at " + self.get_path()


class Database:
    """The Database object is a container for all the supported Pokemon."""
    TYPE_LABELS = {
        'normal': 'ノーマル', 'fire': 'ほのお', 'fighting': 'かくとう', 'water': 'みず',
        'flying': 'ひこう', 'grass': 'くさ', 'poison': 'どく', 'electric': 'でんき',
        'ground': 'じめん', 'psychic': 'エスパー', 'rock': 'いわ', 'ice': 'こおり',
        'bug': 'むし', 'dragon': 'ドラゴン', 'ghost': 'ゴースト', 'dark': 'あく',
        'steel': 'はがね', 'fairy': 'フェアリー',
    }
    POKEMON_TYPES = tuple(TYPE_LABELS)
    FORM_LABELS = {
        'east': 'ひがしのうみ', 'west': 'にしのうみ', 'basculin-blue': 'あおすじ',
        'spring': 'はる', 'summer': 'なつ', 'fall': 'あき', 'winter': 'ふゆ',
        'sandy': 'すなちのミノ', 'trash': 'ゴミのミノ',
        'hail': 'ゆきぐも', 'rain': 'あまみず', 'sun': 'たいよう',
        'attack': 'アタック', 'defense': 'ディフェンス', 'speed': 'スピード',
        'origin': 'オリジン', 'resolute': 'かくごのすがた', 'therian': 'れいじゅう',
        'black': 'ブラック', 'kyurem-white': 'ホワイト', 'pirouette': 'ステップ', 'sky': 'スカイ',
        'fan': 'スピン', 'frost': 'フロスト', 'heat': 'ヒート', 'mow': 'カット', 'wash': 'ウォッシュ',
        'alola': 'アローラのすがた', 'sunshine': 'ポジフォルム', 'zen': 'ダルマモード',
        'female': 'メスのすがた', 'blade': 'ブレードフォルム', 'eternal': 'えいえんのはな',
        'burn': 'ブレイズカセット', 'chill': 'フリーズカセット', 'douse': 'アクアカセット', 'shock': 'イナズマカセット',
        'icy-snow': 'ひょうせつのもよう', 'polar': 'ゆきぐにのもよう', 'tundra': 'せつげんのもよう',
        'continental': 'たいりくのもよう', 'garden': 'ていえんのもよう', 'elegant': 'みやびなもよう',
        'modern': 'モダンなもよう', 'marine': 'マリンのもよう', 'archipelago': 'ぐんとうのもよう',
        'high-plains': 'こうやのもよう', 'sandstorm': 'さじんのもよう', 'river': 'たいがのもよう',
        'monsoon': 'スコールのもよう', 'savanna': 'サバンナのもよう', 'vivillon-sun': 'たいようのもよう',
        'ocean': 'オーシャンのもよう', 'jungle': 'ジャングルのもよう', 'fancy': 'ファンシーなもよう',
        'poke-ball': 'ボールのもよう', 'heart': 'ハートカット', 'star': 'スターカット', 'diamond': 'ダイヤカット',
        'debutante': 'レディカット', 'matron': 'マダムカット', 'dandy': 'ジェントルカット',
        'la-reine': 'クイーンカット', 'kabuki': 'カブキカット', 'pharaoh': 'キングダムカット',
        'blue': 'あおいはな', 'white': 'しろいはな', 'yellow': 'きいろのはな', 'orange': 'オレンジいろのはな',
        '10': '10％フォルム', 'complete': 'パーフェクトフォルム', 'starter': '相棒',
        'original-cap': 'オリジナルキャップ', 'hoenn-cap': 'ホウエンキャップ', 'sinnoh-cap': 'シンオウキャップ',
        'unova-cap': 'イッシュキャップ', 'kalos-cap': 'カロスキャップ', 'alola-cap': 'アローラキャップ',
        'partner-cap': 'キミにきめたキャップ', 'midnight': 'まよなかのすがた', 'lycanroc-dusk': 'たそがれのすがた',
        'pom-pom': 'ぱちぱちスタイル', 'pau': 'ふらふらスタイル', 'sensu': 'まいまいスタイル',
        'school': 'むれたすがた', 'busted': 'ばれたすがた', 'original': '500ねんまえのいろ',
        'minior-red': 'あかいろのコア', 'minior-orange': 'だいだいいろのコア', 'minior-yellow': 'きいろのコア',
        'minior-green': 'みどりいろのコア', 'minior-blue': 'みずいろのコア', 'minior-indigo': 'あおいろのコア',
        'minior-violet': 'むらさきいろのコア', 'necrozma-dusk': 'たそがれのたてがみ', 'dawn': 'あかつきのつばさ',
    }
    FORM_NAMES = {
        'pichu-spiky-eared': 'ギザみみピチュー', 'greninja-ash': 'サトシゲッコウガ',
        'hoopa-unbound': 'ときはなたれしフーパ', 'necrozma-ultra': 'ウルトラネクロズマ',
        'pikachu-rock-star': 'ハードロック・ピカチュウ', 'pikachu-belle': 'マダム・ピカチュウ',
        'pikachu-pop-star': 'アイドル・ピカチュウ', 'pikachu-phd': 'ドクター・ピカチュウ',
        'pikachu-libre': 'マスクド・ピカチュウ', 'pikachu-cosplay': 'おきがえピカチュウ',
    }
    __directory = ""  # The global location of the code.
    MAX_ID = 809  # Highest possible Pokemon ID.
    REGIONS = ('kanto', 'johto', 'hoenn', 'sinnoh', 'unova', 'kalos', 'alola')

    def __init__(self):
        self.__pokemon_list = []
        self.__pokemon_dictionary = {}
        self.__japanese_names = {}
        self.__pokemon_type_dictionary = {}
        self.directory = os.path.dirname(os.path.realpath(__file__))
        for pkmn_t in self.POKEMON_TYPES:
            self.__pokemon_type_dictionary[pkmn_t] = []
        self.__load_data()
        self.__load_extra()
        self.__load_japanese_aliases()

    def __str__(self):
        return "\n".join(str(element) for element in self.__pokemon_list)

    def __contains__(self, pokemon):
        # Check for a Pokemon by ID or name.
        if isinstance(pokemon, int) or str(pokemon).isdigit():
            return self.pokemon_id_exists(int(pokemon))
        elif isinstance(pokemon, str):
            return self.pokemon_name_exists(pokemon)
        else:
            return self.pokemon_name_exists(pokemon.get_name())

    def __len__(self):
        return len(self.__pokemon_list)

    def get_pokemon_of_type(self, pkmn_type: str, single: bool = True):
        pkmns = self.__pokemon_type_dictionary.get(pkmn_type)
        if pkmns is None:
            return None
        return random.choice(pkmns) if single else pkmns

    def display_name(self, pokemon):
        name = pokemon.get_name()
        label = self.__japanese_names.get(name)
        return f"{label} [{name.title()}]" if label else name.title()

    def __form_name(self, pokemon, label):
        name = pokemon.get_name()
        species, _, form = name.partition('-')
        if name in self.FORM_NAMES:
            return self.FORM_NAMES[name]
        if pokemon.is_mega():
            return 'メガ' + label + form.removeprefix('mega').lstrip('-').upper()
        if form == 'primal':
            return 'ゲンシ' + label
        if species == 'unown':
            letter = {'exclamation': '！', 'question': '？'}.get(form, form.upper())
            return f"{label}（{letter}）"
        if form in self.TYPE_LABELS:
            return f"{label}（{self.TYPE_LABELS[form]}タイプ）"
        detail = self.FORM_LABELS.get(name, self.FORM_LABELS.get(form, form))
        return f"{label}（{detail}）"

    def get_all(self):
        # Get all the Pokemon.
        return [pokemon for pokemon in self.__pokemon_list]
        # or... return self.__pokemon_list[:]
        # return a copy of self.__pokemon_list

    def get_kanto(self):
        # Get all the Pokemon from the Kanto region.
        return self.__get_region("kanto")

    def get_johto(self):
        # Get all the Pokemon from the Johto region.
        return self.__get_region("johto")

    def get_hoenn(self):
        # Get all the Pokemon from the Hoenn region.
        return self.__get_region("hoenn")

    def get_sinnoh(self):
        # Get all the Pokemon from the Sinnoh region.
        return self.__get_region("sinnoh")

    def get_unova(self):
        # Get all the Pokemon from the Unova region.
        return self.__get_region("unova")

    def get_kalos(self):
        # Get all the Pokemon from the Kalos region.
        return self.__get_region("kalos")

    def get_alola(self):
        return self.__get_region("alola")

    def get_extra(self):
        # Get all the Extra Pokemon images available.
        return [p for p in self.__pokemon_list if p.is_extra()]

    def get_light(self, threshold=0.4, all_pkmn=False):
        light = [pokemon.get_name() for pokemon in self.__pokemon_list
                 if pokemon.get_dark_threshold() > threshold]
        return light if all_pkmn else random.choice(light)

    def get_dark(self, threshold=0.6, all_pkmn=False):
        dark = [pokemon.get_name() for pokemon in self.__pokemon_list
                if pokemon.get_dark_threshold() < threshold]
        return dark if all_pkmn else random.choice(dark)

    def __get_region(self, region):
        # Helper method for getting all the Pokemon of a specified region.
        return [pokemon for pokemon in self.__pokemon_list
                if pokemon.get_region() == region and not pokemon.is_extra()]

    def get_random(self):
        # Select a random Pokemon from the database.
        return random.choice(self.__pokemon_list)

    def get_random_from_region(self, region):
        # Get a random Pokemon from a specific region.
        return random.choice(self.__get_region(region))

    def pokemon_id_exists(self, identifier):
        # Check for Pokemon by ID.
        identifier = int(identifier)
        return 0 < identifier <= self.MAX_ID

    def pokemon_name_exists(self, name):
        # Check for Pokemon by Name.
        if not isinstance(name, str):
            return False
        return self.__normalize_name(name) in self.__pokemon_dictionary

    def get_pokemon(self, pokemon):
        # Get a Pokemon by name or ID.
        if isinstance(pokemon, Pokemon):
            return pokemon
        if not isinstance(pokemon, (int, str)):
            raise Exception("The parameter Pokemon must be of type integer" +
                            " or string.")
        if isinstance(pokemon, str):
            pokemon = self.__normalize_name(pokemon)
        if pokemon not in self:
            raise Exception("No such Pokemon in the database.")
        if isinstance(pokemon, int) or str(pokemon).isdigit():
            return self.get_pokemon_by_id(int(pokemon))
        else:
            return self.get_pokemon_by_name(pokemon)

    def get_pokemon_by_name(self, name):
        # Get a Pokemon by its name.
        if not isinstance(name, str):
            raise TypeError("The type of name must be a string.")
        normalized_name = self.__normalize_name(name)
        if not self.pokemon_name_exists(normalized_name):
            raise Exception("No such Pokemon in the database.")
        return self.__pokemon_dictionary[normalized_name]

    def get_pokemon_by_id(self, identifier):
        # Get a Pokemon by its ID.
        if not isinstance(identifier, int) and not str(identifier).isdigit():
            raise TypeError("The Pokemon ID must be a number.")
        identifier = int(identifier)
        if not self.pokemon_id_exists(identifier):
            raise Exception("The Pokemon ID must be between 1 and " +
                            str(self.MAX_ID) + " inclusive.")
        # Subtract 1 to convert to 0 base indexing.
        return self.__pokemon_list[identifier - 1]

    def names_with_prefix(self, prefix):
        # Return Pokemon who's names begin with the specified prefix.
        return [pokemon for pokemon in self.__pokemon_list
                if str(pokemon.get_name()).startswith(prefix)]

    def names_with_infix(self, infix):
        # Return Pokemon who's names contains the specified infix.
        return [pokemon for pokemon in self.__pokemon_list
                if infix in str(pokemon.get_name())]

    def __load_data(self):
        # Load all the Pokemon data. This does not include the 'Extra' Pokemon.
        with open(os.path.join(self.directory, "Data", "pokemon.txt"), 'r') as data_file:
            # Load everything but the Pokemon from the 'Extra' folder.
            for i, line in enumerate(data_file):
                identifier = int(i) + 1
                pkmn_data = line.strip().split()
                name = pkmn_data[0]
                dark_threshold = pkmn_data[1]
                pkmn_type = pkmn_data[2]
                pkmn_type_snd = pkmn_data[3] if len(pkmn_data) >= 4 else ""
                identifier = '{:03}'.format(identifier)
                region = self.__determine_region(identifier)
                path = os.path.join(self.__determine_folder(identifier), f"{identifier}.jpg")
                pokemon = Pokemon(identifier, name, region, path, pkmn_type,
                                  pkmn_type_snd, dark_threshold)
                self.__pokemon_type_dictionary[pkmn_type].append(pokemon)
                if pkmn_type_snd != '':
                    self.__pokemon_type_dictionary[pkmn_type_snd]\
                        .append(pokemon)
                self.__pokemon_list.append(pokemon)
                self.__pokemon_dictionary[self.__normalize_name(
                    pokemon.get_name())] = pokemon

    def __load_extra(self):
        """Load all the file names of the images in the Extra folder."""
        extra_dir = os.path.join(self.directory, "Images", "Extra")
        with open(os.path.join(self.directory, "Data", "extra.txt"), encoding="utf-8") as data:
            forms = {name: fields for name, *fields in (line.split() for line in data if line.strip())}
        for file in os.listdir(extra_dir):
            name, ext = os.path.splitext(file.lower())
            if ext == '.jpg':
                path = os.path.join(extra_dir, file)
                father = self.__pokemon_dictionary.get(name.split("-")[0])
                if name in forms:
                    level, primary, *secondary = forms[name]
                    region = 'alola' if name.endswith('-alola') else father.get_region()
                    pokemon = Pokemon(None, name, region, path,
                                      primary, secondary[0] if secondary else "", level)
                elif father is not None:
                    pokemon = Pokemon(None, name, father.get_region(),
                                      path, father.get_pkmn_type(),
                                      father.get_pkmn_type_secondary(),
                                      father.get_dark_threshold())
                else:
                    pokemon = Pokemon(None, name, None, path, None, None, 0.5)
                if name in self.__pokemon_dictionary:
                    raise Exception("Duplicate names detected.\nThe name of "
                                    + "the file " + str(name) + ".jpg in the "
                                    + "folder 'Extra' must be changed.")
                self.__pokemon_list.append(pokemon)
                self.__pokemon_dictionary[self.__normalize_name(
                    pokemon.get_name())] = pokemon

    def __load_japanese_aliases(self):
        """
        Load Japanese aliases from Data/pokemon_ja.txt.
        Each line must match the Pokemon with the same 1-based ID.
        """
        aliases_path = os.path.join(self.directory, "Data", "pokemon_ja.txt")
        if not os.path.isfile(aliases_path):
            return

        with open(aliases_path, "r", encoding="utf-8") as aliases_file:
            for idx, line in enumerate(aliases_file, start=1):
                alias = self.__normalize_name(line)
                if not alias:
                    continue
                if idx > self.MAX_ID:
                    break

                pokemon = self.get_pokemon_by_id(idx)
                existing = self.__pokemon_dictionary.get(alias)
                if existing is not None and existing != pokemon:
                    raise Exception("Duplicate localized names detected: "
                                    + alias)
                self.__pokemon_dictionary[alias] = pokemon
                self.__japanese_names[pokemon.get_name()] = line.strip()

        for pokemon in self.get_extra():
            name = pokemon.get_name()
            base = self.__japanese_names.get(name.partition('-')[0])
            if not base:
                continue
            label = self.__form_name(pokemon, base)
            self.__japanese_names[name] = label
            aliases = [label, label.replace('（', '').replace('）', '')]
            if name.endswith('-alola'):
                aliases.append('アローラ' + base)
            for alias in aliases:
                if self.__pokemon_dictionary.setdefault(self.__normalize_name(alias), pokemon) is not pokemon:
                    raise ValueError("Duplicate localized name: " + alias)

    def __determine_region(self, identifier):
        """Determine which region a Pokemon is from."""
        identifier = int(identifier)
        if identifier < 1:
            raise Exception("Pokemon ID cannot be less than 1.")
        if identifier < 152:
            return "kanto"
        elif identifier < 252:
            return "johto"
        elif identifier < 387:
            return "hoenn"
        elif identifier < 494:
            return "sinnoh"
        elif identifier < 650:
            return "unova"
        elif identifier < 722:
            return "kalos"
        elif identifier <= self.MAX_ID:
            return "alola"
        else:
            raise Exception(f"Pokemon ID cannot be greater than {self.MAX_ID}.")

    def __determine_folder(self, identifier):
        # Determine which folder a Pokemon is from.
        suffix_dict = {"kanto": "I - Kanto",
                       "johto": "II - Johto",
                       "hoenn": "III - Hoenn",
                       "sinnoh": "IV - Sinnoh",
                       "unova": "V - Unova",
                       "kalos": "VI - Kalos",
                       "alola": "VII - Alola"}
        suffix = suffix_dict.get(self.__determine_region(identifier))
        return os.path.join(self.directory, "Images", f"Generation {suffix}")

    @staticmethod
    def __normalize_name(name):
        if not isinstance(name, str):
            return name
        return unicodedata.normalize('NFKC', name.strip()).lower()
