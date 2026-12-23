"""Approved Parklands address options used during registration."""


def _numbers(values):
    return tuple(values.split())


LANE_NUMBERS = {
    "parklands_place": ("Parklands Place", _numbers("5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 36 38 40 42 44 46 48 50 52 54 56 58 60 62 64 66 68 70 72 74 76 78 80 82 84 86")),
    "parklands_parade": ("Parklands Parade", _numbers("2 4 50 52 54 56 58")),
    "parklands_row": ("Parklands Row", _numbers("1 2 3 4 5 6 7 8 9 10 12 14 16")),
    "parklands_downs": ("Parklands Downs", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 19 21")),
    "parklands_cove": ("Parklands Cove", _numbers("1 2 3 4 5 6 8 10 11 12 14")),
    "parklands_wood": ("Parklands Wood", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 70 72 74 76 78 80 82 84 86 88 90 92 94 96")),
    "parklands_links": ("Parklands Links", _numbers("1 3 4 5 6 7 8 9 11 13 15 17 18 24 26 28 30 32 34 36 38 40 42 44 46 48 50 52 54 56 58 60 62")),
    "garter_green": ("Garter Green", _numbers("2 4 6 8 10 12 14 16 18")),
    "parklands_terrace": ("Parklands Terrace", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 23 25 27 29 31 33 35 37 39 41 43 45 47 49")),
    "parklands_gardens": ("Parklands Gardens", _numbers("1 3 5 7 9 11 13 15 17 19 21")),
    "parklands_gables": ("Parklands Gables", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 18 20")),
    "parklands_boulevard": ("Parklands Boulevard", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 35 37 39 41 43 45 47 49 51 53 55 57 59 61 63 65 67 69 71 73 75 77 79")),
    "parklands_green": ("Parklands Green", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36")),
    "parklands_walk": ("Parklands Walk", _numbers("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 18 20 22 24 26")),
    "parklands_gate": ("Parklands Gate", _numbers("1 2 3 4 6 8 10 12 14 16 18 20 22 24 26 28 30 32 34 36 38 40 42 44 46")),
    "parklands_park": ("Parklands Park", _numbers("1 2 3 4 5 7 9 11 13 15 17 19 21 23")),
    "garter_row": ("Garter Row", _numbers("2 4 6 8 10 12")),
    "garter_terrace": ("Garter Terrace", _numbers("2 4 6 8 10 12 14 16 18 20 22 24 26 28 30 32")),
}

LANE_CHOICES = [(key, label) for key, (label, _) in LANE_NUMBERS.items()]
