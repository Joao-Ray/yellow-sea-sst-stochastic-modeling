from fractions import Fraction as F
from pathlib import Path
import csv,hashlib
for row in csv.DictReader(open('DATA_MANIFEST.csv')):
 assert hashlib.sha256(Path(row['file']).read_bytes()).hexdigest()==row['sha256']
assert F('0.04634')+F('0.00366')==F('.05')
assert F(149409637,3*10**9)<F('.049803213')
assert 1-F(147247087,3*10**9)>F('.950917637')
assert F(168752685865,6*10**9)<F('28.125447645')<F('24.48')*F('1.149')
assert F('28.3384752025')<F('23.7715')*F('1.193')
assert F('28.3384752025')>F('24.48')*F('1.15')
assert F(168752685865,6*10**9)>F('23.7715')*F('1.15')
assert hashlib.sha256(Path('comparator/PROTOCOL.md').read_bytes()).hexdigest()=='70540d4fd989436eebf936db2f4294d1d4e7d55dec6e009e901849badf76fd6a'
print('source hashes, frozen protocol and rational display bounds passed')
