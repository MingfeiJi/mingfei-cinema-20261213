from pathlib import Path
f=Path('atelier.py');s=f.read_text().replace("os.getenv('GPU','1')","os.getenv('GPU','0')").replace('person.build()','person.build()\nfrom coiffe import hair\nhair(person)')
f.write_text(s)
