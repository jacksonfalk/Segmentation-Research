from pathlib import Path
import random

DATA_ROOT = Path(__file__).resolve().parents[1] / 'legacy' / 'PhonemeDiscovery' / 'corpus'
CONDITIONS = ('gold', 'seg', 'rand')
SEED = 236148
BOUNDARY_MARKERS = {'<s>', '</s>'}

def split_word(word: str, rng: random.Random) -> str:
    phones = word.split(':')
    split_phones = []
    
    for phone in phones:
        if phone in BOUNDARY_MARKERS:
            split_phones.append(phone)
        else:
            split_phones.append(f'{phone}_{rng.randrange(2)}')

    return ':'.join(split_phones)

for condition in CONDITIONS:
    folder = DATA_ROOT / f'corpus_{condition}'
    source = folder / 'phonemic.Eng'
    destination = folder / 'split2.Eng'

    if not source.is_file():
        raise FileNotFoundError(f'Missing input file: {source}')

    rng = random.Random(SEED)
    line_count = 0

    with source.open(encoding='utf-8') as input_file, \
        destination.open('w', encoding='utf-8') as output_file:
        for line in input_file:
            if not line.strip():
                output_file.write(line)
                continue

            words = line.split()
            output_file.write(' '.join(split_word(word, rng) for word in words) + '\n')
            line_count += 1

    print(f'{condition}: wrote {destination} ({line_count} nonblank lines)')