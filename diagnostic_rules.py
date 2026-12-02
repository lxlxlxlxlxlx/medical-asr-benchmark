"""Frozen symmetric diagnostic rules from the benchmark runs."""
import re

MINIMAL_FILLER=re.compile(r'\b(?:uh|um|uhm|umm|erm|hmm|mm|mhm|mmm|ah)\b')
DISCOURSE=re.compile(r'\b(?:you know|i mean|you see|oh|yeah|yep|yup|okay|ok)\b')
FORMATS=[
 (r'\bmilligrams?\b','mg'),(r'\bmillimeters?\b','mm'),
 (r'\bmilliliters?\b','ml'),(r'\bcentimeters?\b','cm'),
 (r'\bmicrograms?\b','mcg'),(r'\bkilograms?\b','kg'),
 (r'\b(?:a fib|afib)\b','afib'),(r'\b(?:apo b|apob)\b','apob'),
 (r'\b(?:l p a|lp a|lpa)\b','lpa'),
 (r'\ball right\b','alright'),(r'\bfollow up\b','followup'),
 (r'\bup front\b','upfront'),(r'\btime frame\b','timeframe'),
 (r'\bhealth care\b','healthcare'),(r'\bnon invasive\b','noninvasive'),
 (r'\bnon inferiority\b','noninferiority'),(r'\bnon inferior\b','noninferior'),
 (r'\bpost procedure\b','postprocedure'),(r'\blife long\b','lifelong'),
 (r'\bgall bladder\b','gallbladder'),(r'\bhyper triglyceridemia\b','hypertriglyceridemia'),
 (r'\bhyper triglycerides\b','hypertriglycerides'),(r'\bok\b','okay'),
]
COMMAND_PATTERN = r"\b(?:new\s+paragraph|new\s+line|newline|(?:open|close)\s+parenthes(?:is|es)|comma|period|colon(?!\s+cancer\b)|semicolon|hyphen)\b"
COMMAND = re.compile(COMMAND_PATTERN)
