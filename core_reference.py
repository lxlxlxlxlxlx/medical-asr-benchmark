"""Recover the frozen Core IM reference from a publisher episode page saved as HTML."""
import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path


class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag in ('p','div','br','li','h3','h4','h5'):self.parts.append('\n')
 def handle_endtag(self,tag):
  if tag in ('p','div','li','h3','h4','h5'):self.parts.append('\n')
 def handle_data(self,data):self.parts.append(data)

def plain(s):
 p=Plain();p.feed(s);return '\n\n'.join(' '.join(x.split()) for x in ''.join(p.parts).splitlines() if x.strip())

def section(s,name):
 m=re.search(r'<h[23][^>]*id=[\"\']'+re.escape(name)+r'[\"\'][^>]*>.*?</h[23]>',s,re.S|re.I)
 if not m:return ''
 rest=s[m.end():];end=re.search(r'<h[23]\b|</div>',rest,re.I);return rest[:end.start()] if end else rest

ANCHORS={
 1:'So let’s start out by talking about the most concerning part first',
 2:'One area where colorectal cancer screening really gets nuanced',
 3:'Okay, so let’s say we’re thinking about screening colonoscopies',
 4:'Shreya, one update I didn’t fully appreciate before reading these guidelines',
 5:'I think a lot of us are taught that colorectal cancer is something',
 6:'My spiel about naltrexone for patients',
 7:'Almost everyone will experience grief in their personal lives',
 8:'All right, Jahnavi, let’s set the foundation',
 9:'So Jen, before we jump into cases',
 10:'All right, so let’s get started with the top two practice changing highlights',
}
HEADINGS={
 1:['What the Watchman is, and why it should work?','The checkered history: PROTECT-AF and PREVAIL','The plot continues: PRAGUE-17, OPTION, OCEAN, and CLOSURE-AF','CHAMPION-AF: the biggest test yet','READING THE FINE PRINT','A local solution to a systemic problem','How patients hear about it','So what do we tell our patients?','Takeaways'],
 2:['Screening Colonoscopy >75 yo?','Population Health'],
 3:['Screening Options Besides Colonoscopy','Colonoscopy and Frequency'],
 4:['Check a non-HDL-C or ApoB if TGs are ≥150 mg/dL','Address waist circumference and lifestyle before meds for high TGs','Order a fasting or nonfasting lipid panel?','When do you reach for TG-lowering medications?','Don’t miss familial chylomicronemia syndrome (FCS)'],
 6:['#1: Naltrexone','#2: Acamprosate','#3: Topiramate','#4: Other meds','#5: Detox and rehab blind spots'],
 7:['Introduction','What is clinician grief?','Types of Loss','“Loss of a close relationship with a particular patient”','“Loss due to professional’s identification with the pain of family members”','“Loss of one’s unmet goals and expectations and one’s professional self-image and role”','“Loss related to one’s personal system of beliefs and assumptions about life”','“Past unresolved losses or anticipated future losses”','“The death of the self”','Coping','Conclusion'],
 8:['Pearl 1: Gallbladder Problems Spectrum','Pearl 2: Choose Imaging Strategically: Start with RUQ US, Escalate as Needed','Pearl 3: Biliary Tree Diagnostics','Pearl 4: Invasives that are Diagnostic and Therapeutic','Pearl 5: Stenting in ERCP'],
}

def extract(episode_id, page):
    number = int(episode_id[:2])
    transcript = section(page, "transcript")
    if number == 9:
        transcript = transcript.split("<ul>")[0]
    paragraphs = []
    for html in re.findall(r"<p\b[^>]*>(.*?)</p>", transcript, re.S):
        paragraph = plain(html)
        if paragraph in HEADINGS.get(number, []):
            continue
        paragraph = re.sub(r"^(?:Dr\.\s+[^:]{1,65}|Danai Papadatou|Aaron Bowman):\s*", "", paragraph)
        if paragraph:
            paragraphs.append(paragraph)
    text = "\n\n".join(paragraphs)
    return text[text.index(ANCHORS[number]):] + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id")
    parser.add_argument("episode_html", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    corpus = json.loads((Path(__file__).parent / "data/corpus.json").read_text())
    episodes = {r["id"]: r for r in corpus if r["dataset"] == "core-im-podcast"}
    if args.id not in episodes:
        parser.error("Use a Core IM id from data/corpus.json")
    result = extract(args.id, args.episode_html.read_text(encoding="utf-8")).encode("utf-8")
    if hashlib.sha256(result).hexdigest() != episodes[args.id]["reference_file_sha256"]:
        parser.error("The publisher page differs from the frozen reference")
    args.output.write_bytes(result)
