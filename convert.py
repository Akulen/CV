from argparse import ArgumentParser
import json
import re
import sys
import html_utils as hu

def html2dash(s):
    return s.replace('--', '–')

def html3dash(s):
    return s.replace('---', '—')

def htmltexb(s):
    return re.sub("\\\\textbf{([^}]*)}", "<b>\\1</b>", s)

cnt = 0
def htmltexem(s):
    return re.sub("\\\\textit{([^}]*)}", "<em>\\1</em>", s)

def borderNotFirst(first):
    if first:
        return ""
    return " class='bordertop'"

def fand(s):
    if s == "":
        return ""
    return ", " + s

def oxfordcomma(s):
    return s.replace(" and", ",", s.count(" and") - 1).replace(" and", ", and")

def highlightme(s):
    return s.replace("Tomas Rigaux", "<em>Tomas Rigaux</em>")

def clean(s):
    return re.sub("[{}]", "", s)

def opt(d, k, pref="", em=False):
    if k not in d or d[k] == "":
        return ""
    v = clean(d[k])
    return ", " + pref + " " + (f'<em>{v}</em>' if em else v)

parser = ArgumentParser(
    prog='CV Converter',
    description='Converts `cv.json` to pdf or html or `bib.json` to `cv.bib`'
)
parser.add_argument('format', nargs='?', default='pdf', help='Format to convert to. Either `pdf`, `html` or `bib`')
args = parser.parse_args()

with open('cv.json', 'r') as f:
    cv = json.load(f)
with open('bib.json', 'r') as f:
    bib = json.load(f)

pro_mode = False
if args.format == 'pdfpro':
    args.format = 'pdf'
    pro_mode = True
if args.format == 'pdf':
    with open(f'cv{'pro' if pro_mode else ''}.tex', 'w') as f:
        sys.stdout = f
        import tex
        print(tex.snips['intro'])

        print('\\name{' + cv['profile']['firstName'] + "}{" + cv['profile']['lastName'] + "}")
        if not pro_mode:
            print('\\address{' + cv['profile']['address']['road'] + "}{" + cv['profile']['address']['postCode'] + ' ' + cv['profile']['address']['city'] + ', ' + cv['profile']['address']['country'] + "}")
            print('\\phone[mobile]{' + cv['profile']['phone'] + '}')
        print('\\email{' + cv['profile']['email'] + '}')
        print('\\homepage{' + cv['profile']['homepage'] + '}')
        print('\\social[github]{' + cv['profile']['social']['github'] + '}')

        print(tex.snips['documentStart'])

        sections = {}

        sections['Education'] = '\n'.join(
            f'    \\cventry{{{ed['years']}}}{{{ed['name']}}}{{{ed['place']}}}'
            f'{{{ed['location']}}}{{{ed.get('title', '')}}}'
            f'{{{ed.get('extra', '')}}}'
            for ed in cv['education']
        )
        sections['Skills'] = '\n'.join(
            f'    \\cvitem{{{tp}}}{{{', '.join(ls)}}}'
            for tp, ls in cv['skills'].items()
        )
        sections['Experience'] = '\n'.join(
            '    \\noindent\\begin{minipage}{\\linewidth}\n'
            f'        \\cvitem{{{exp['years']}}}{{{exp['position']}}}' +
            (
                f'        \\cvitem{{}}{{{exp['description']}}}'
                if exp['description'] != ''
                else ''
            ) +
            '\\end{minipage}\\par\\addvspace{.25em}'
            for exp in cv['experience']
        )
        # print('\n\\newpage\n')
        sections['Teaching'] = '\n'.join(
            f'    \\cventry{'' if 'location' in tea else 'nocomma'}'
            f'{{{tea['years']}}}{{{tea['position']}}}{{{tea['details']}}}'
            f'{{{tea.get('location', tea.get('contest'))}}}{{}}{{}}{{}}'
            for tea in cv['teaching']
        )
        sections['Competitions and Awards'] = '\n'.join(
            f'    \\cvitem{{{awa['year']}}}{{{awa['rank']}}}'
            for awa in cv['awards']
        )
        sections['bib'] = \
            tex.snips['biblio'] + f'\\bibliography{{{cv['bibliography']}}}'

        sections['Language'] = '\n'.join(
            f'    \\cvitemwithcomment{{{lan['language']}}}{{{lan['level']}}}'
            f'{{{lan['experience']}}}'
            for lan in cv['language']
        )

        order = sections.keys()
        if pro_mode:
            order = [
                'Education', 'bib', 'Experience', 'Skills',
                'Competitions and Awards', 'Teaching', 'Language'
            ]
        for sec in order:
            if sec != 'bib':
                print(f'\n\\section{{{sec}}}')
            print(sections[sec])

        print(tex.snips['end'])
elif args.format == 'bib':
    with open('cv.bib', 'w') as f:
        sys.stdout = f
        for entry in bib:
            print(f'@{entry["type"]}{{{entry["name"]},')
            for key in entry.keys():
                if key not in ['type', 'name']:
                    print(f'    {key} = {{{entry[key]}}},')
            print('}')

    def make_entry(i, entry, fancy=False):
        print('    <tr>')
        url = None
        if 'address' in entry:
            url = entry['address']
        elif 'url' in entry:
            url = entry['url']
        print('      <th scope="row">', end='')
        if url:
            print(f'<a href="{url}">', end='')
        if url and fancy:
            print('<i class="fa-solid fa-file-pdf"></i>', end='')
        else:
            print(f'[{i}]', end='')
        if url:
            print('</a>', end='')
        print('</th>')
        print(f'      <td>{highlightme(oxfordcomma(entry["author"]))}. ',end='')
        print(f'{clean(entry["title"])}', end='')
        print(f'{opt(entry, "howpublished")}', end='')
        print(f'{opt(entry, "booktitle", "In", True)}, ', end='')
        print(f'{entry["year"]}', end='')
        print(f'{opt(entry, "eprint")}.</td>')
        print('    </tr>')

    with open('biblio.html', 'w') as f:
        sys.stdout = f
        print(hu.sectionHead('Publications'))
        for i, entry in enumerate(bib):
            make_entry(i, entry)
        print(hu.sectionEnd())

    with open('pubs.html', 'w') as f:
        sys.stdout = f

        entries = {}
        for entry in bib:
            if entry['year'] not in entries:
                entries[entry['year']] = []
            entries[entry['year']].append(entry)
        i = 0
        for year in sorted(entries.keys(), reverse=True):
            print(hu.sectionHead(year))
            for entry in entries[year]:
                make_entry(i, entry, fancy=True)
            print(hu.sectionEnd())
            i += 1
elif args.format == 'html':
    with open('cv.html', 'w') as f:
        sys.stdout = f
        print(hu.sectionHead('Education'))
        for ed in cv['education']:
            print('    <tr>')
            print(f'      <th scope="row">{html2dash(ed["years"])}</th>')
            print(f'      <td><b>{html3dash(ed["name"])}</b>, <em>{ed["place"]}</em>{fand(ed["location"])}</td>')
            print('    </tr>')
            if 'extra' not in ed: continue
            print('    <tr>')
            print(f'      <th scope="row"></th>')
            print(f'      <td>{ed["extra"]}</td>')
            print('    </tr>')
        print(hu.sectionEnd())

        print(hu.sectionHead('Skills'))
        for tp, ls in cv['skills'].items():
            print('    <tr>')
            print(f'      <th scope="row">{tp}</th>')
            print(f'      <td>{", ".join(ls)}</td>')
            print('    </tr>')
        print(hu.sectionEnd())

        print(hu.sectionHead('Experience'))
        first = True
        for exp in cv['experience']:
            print(f'    <tr{borderNotFirst(first)}>')
            print(f'      <th scope="row">{html2dash(exp["years"])}</th>')
            print(f'      <td>{htmltexb(exp["position"])}</td>')
            print('    </tr>')
            if exp['description'] != '':
                print('    <tr>')
                print('      <th scope="row"></th>')
                print(f'      <td>{htmltexem(exp["description"])}</td>')
                print('    </tr>')
            first = False
        print(hu.sectionEnd())

        print(hu.sectionHead('Teaching'))
        for tea in cv['teaching']:
            print('    <tr>')
            print(f'      <th scope="row">{html2dash(tea["years"])}</th>')
            if 'location' in tea:
                print(f'      <td><b>{tea["position"]}</b>, <em>{tea["details"]}</em>, {tea["location"]}</td>')
            else:
                print(f'      <td><b>{tea["position"]}</b> <em>{tea["details"]}</em> {tea["contest"]}</td>')
            print('    </tr>')
        print(hu.sectionEnd())

        print(hu.sectionHead('Competitions and Awards'))
        for awa in cv['awards']:
            print('    <tr>')
            print(f'      <th scope="row">{html2dash(awa["year"])}</th>')
            print(f'      <td>{html3dash(awa["rank"])}</td>')
            print('    </tr>')
        print(hu.sectionEnd())

        print("{% include 'biblio.html' %}")

        print(hu.sectionHead('Language'))
        for lan in cv['language']:
            print('    <tr>')
            print(f'      <th scope="row">{html2dash(lan["language"])}</th>')
            print(f'      <td>{lan["level"]}<span class="experience">{lan["experience"]}</span></td>')
            print('    </tr>')
        print(hu.sectionEnd())

        print('''<p style="float: right"><a href="{{ url_for('static', filename='cv.pdf') }}" style="text-decoration: none;">Download</a> the pdf</p>''')
else:
    raise NotImplementedError(f'{args.format} is not a valid format for this converter')
