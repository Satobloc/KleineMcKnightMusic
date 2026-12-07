#!/usr/bin/env python3
"""Random two-hopper, two-document whole-word rhyme pull. All selection is coded."""
from __future__ import annotations
import argparse, json, random, re
from pathlib import Path

TEXT_EXTENSIONS={".txt",".md",".markdown",".csv",".tsv",".json",".jsonl",".yaml",".yml",".toml",".ini",".cfg",".xml",".html",".htm",".rst",".log"}
EXCLUDED={"NO-PULL_REF_HOPPER"}
SKIP={".ds_store","thumbs.db","desktop.ini","gitignore.txt"}
MAX_BYTES=25*1024*1024
TOKEN_RE=re.compile(r"\S+")
UNIT_RE=re.compile(r"[^_\s]+")
WORD_RE=re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
VOWELS={"AA","AE","AH","AO","AW","AY","EH","ER","EY","IH","IY","OW","OY","UH","UW"}

def json_string_segments(value, path="$"):
    """Return JSON string leaves with their exact structural paths."""
    segments=[]
    if isinstance(value,str):
        if value.strip(): segments.append({"field_path":path,"text":value})
    elif isinstance(value,list):
        for i,item in enumerate(value):
            segments.extend(json_string_segments(item,f"{path}[{i}]"))
    elif isinstance(value,dict):
        for key,item in value.items():
            escaped=str(key).replace("~","~0").replace("/","~1")
            segments.extend(json_string_segments(item,f"{path}/{escaped}"))
    return segments


def load_docs(corpus,json_mode="structured"):
    result={}
    for hd in sorted(p for p in corpus.iterdir() if p.is_dir() and p.name not in EXCLUDED):
        docs=[]
        for p in sorted(hd.rglob("*")):
            if not p.is_file() or p.name.lower() in SKIP: continue
            try:
                if p.stat().st_size>MAX_BYTES: continue
                suffix=p.suffix.lower()
                if suffix in {".json",".jsonl"} and json_mode=="structured":
                    raw=p.read_text(encoding="utf-8-sig")
                    if suffix==".json":
                        segments=json_string_segments(json.loads(raw))
                    else:
                        segments=[]
                        for line_no,line in enumerate(raw.splitlines(),1):
                            if not line.strip(): continue
                            segments.extend(json_string_segments(json.loads(line),f"$[line:{line_no}]"))
                else:
                    raw=p.read_text(encoding="utf-8-sig") if suffix in TEXT_EXTENSIONS else p.stem.replace("_"," ").replace("-"," ")
                    segments=[{"field_path":None,"text":raw}] if raw.strip() else []
            except (OSError,UnicodeError): continue
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {p.relative_to(corpus).as_posix()}: {exc}") from exc
            if segments:
                docs.append({"path":p.relative_to(corpus).as_posix(),"segments":segments})
        if docs: result[hd.name]=docs
    return result

def rhyme_key(word,cmu):
    variants=cmu.get(word.lower().replace("’","'"))
    if not variants: return None
    phones=variants[0]
    nuclei=[i for i,p in enumerate(phones) if p[:2] in VOWELS]
    if not nuclei: return None
    # Whole-word rhyme: last stressed vowel nucleus through final consonant.
    stressed=[i for i in nuclei if phones[i][-1:] in {"1","2"}]
    start=stressed[-1] if stressed else nuclei[-1]
    return tuple(re.sub(r"[012]$","",p) for p in phones[start:])

def format_line(line):
    # Formatting is applied only after source excerpts have been compiled.
    line=line.replace("_","-")
    line=re.sub(r'["“”]',"",line)
    # Strip quote delimiters while preserving apostrophes inside words.
    line=re.sub(r"(?<![A-Za-z])['‘’]|['‘’](?![A-Za-z])","",line)
    line=re.sub(r'\s+([,;:!?\.])',r'\1',line)
    line=re.sub(r'([\[({])\s+',r'\1',line)
    line=re.sub(r'\s+(\]|\)|})',r'\1',line)
    return re.sub(r'\s+'," ",line).strip()

def collect(text,cmu,field_path=None):
    # Underscores split lexical units for matching and context-window counting.
    # Excerpts are sliced from original text; underscores become hyphens only
    # in the post-compilation formatting pass.
    units=list(UNIT_RE.finditer(text))
    result={}
    for ti,m in enumerate(units):
        raw=m.group()
        wm=WORD_RE.search(raw)
        if not wm: continue
        word=wm.group()
        key=rhyme_key(word,cmu)
        if not key: continue
        first=max(0,ti-6)
        line=text[units[first].start():m.end()]
        result.setdefault(key,[]).append({
            "line":line,"word":word,"normalized_word":word.lower().replace("’","'"),
            "token_index":ti,"phonemes":list(key),"source_token":raw,"source_field":field_path,
            "char_span":[m.start(),m.end()]
        })
    return result

def collect_document(doc,cmu):
    result={}
    for segment in doc["segments"]:
        found=collect(segment["text"],cmu,segment["field_path"])
        for key,items in found.items():
            result.setdefault(key,[]).extend(items)
    return result


def occurrence_id(item):
    return (item.get("source_field") or "$",item["token_index"],item["normalized_word"])


def distinct_pair(left,right,rng,used_left,used_right):
    candidates=[(a,b) for a in left for b in right
                if a["normalized_word"]!=b["normalized_word"]
                and occurrence_id(a) not in used_left
                and occurrence_id(b) not in used_right]
    if not candidates:
        candidates=[(a,b) for a in left for b in right if a["normalized_word"]!=b["normalized_word"]]
    if not candidates: return None
    a,b=rng.choice(candidates)
    used_left.add(occurrence_id(a))
    used_right.add(occurrence_id(b))
    return a,b

def random_seven_tokens(text,rng):
    units=list(UNIT_RE.finditer(text))
    if not units:return ""
    if len(units)<=7:return text[units[0].start():units[-1].end()]
    i=rng.randrange(len(units)-6)
    return text[units[i].start():units[i+6].end()]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--corpus",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--seed",type=int,required=True)\n    ap.add_argument("--json-mode",choices=("structured","raw"),default="structured")
    args=ap.parse_args()
    try: import cmudict
    except ImportError as e: raise SystemExit("DEPENDENCY_MISSING: install cmudict") from e
    rng=random.Random(args.seed)
    hoppers=load_docs(args.corpus.resolve(),args.json_mode)
    if len(hoppers)<2: raise SystemExit("Need at least two eligible hoppers.")
    cmu=cmudict.dict()
    hopper_names=sorted(hoppers)
    best=None
    # Randomly probe document pairs; prefer a pair with eight usable rhyme classes.
    # If none is found within the bounded search, retain a randomly encountered
    # pair having the largest usable class count (ties are randomized).
    for attempt in range(1,1001):
        selected_hoppers=rng.sample(hopper_names,2)
        docs=[rng.choice(hoppers[h]) for h in selected_hoppers]
        occ=[collect(d["text"],cmu) for d in docs]
        shared=[key for key in set(occ[0]) & set(occ[1])
                if any(a["normalized_word"]!=b["normalized_word"]
                       for a in occ[0][key] for b in occ[1][key])]
        shared.sort()
        if best is None or len(shared)>len(best["shared"]):
            best={"hoppers":selected_hoppers,"docs":docs,"occ":occ,"shared":shared,"attempt":attempt}
        elif len(shared)==len(best["shared"]) and rng.random()<0.25:
            best={"hoppers":selected_hoppers,"docs":docs,"occ":occ,"shared":shared,"attempt":attempt}
        if len(shared)>=8:
            best={"hoppers":selected_hoppers,"docs":docs,"occ":occ,"shared":shared,"attempt":attempt}
            break
    selected_hoppers,docs,occ,shared=best["hoppers"],best["docs"],best["occ"],best["shared"]
    selection_attempts=best["attempt"]
    rng.shuffle(shared)
    selected=shared[:8]
    used=[set(),set()]
    lines=[]; trace=[]
    for block in range(4):
        pair=selected[block*2:block*2+2]
        if len(pair)<2: break
        picked_by_slot={}
        for slot,key in zip(("A","B"),pair):
            picked=distinct_pair(occ[0][key],occ[1][key],rng,used[0],used[1])
            if picked is not None: picked_by_slot[slot]=(key,picked)
        # Restore interleaving: Doc 1 A/B, then Doc 2 A/B.
        for label,slot,side in (("doc1_A","A",0),("doc1_B","B",0),
                                ("doc2_A","A",1),("doc2_B","B",1)):
            if slot not in picked_by_slot: continue
            key,picked=picked_by_slot[slot]
            item=picked[side]
            lines.append(item["line"])
            trace.append({"line_number":len(lines),"slot":label,"rhyme_phonemes":list(key),**item})
    fallback=[]
    while len(lines)<16:
        di=rng.randrange(2); segment=rng.choice(docs[di]["segments"]); line=random_seven_tokens(segment["text"],rng)
        lines.append(line)
        fallback.append({"line_number":len(lines),"document_index":di+1,"line":line,"reason":"insufficient distinct shared word-rhyme classes"})
    args.out.mkdir(parents=True,exist_ok=True)
    compiled_lines=[format_line(line) for line in lines]
    rendered=[]
    for i in range(0,len(compiled_lines),4):
        if rendered: rendered.append("===")
        stanza=compiled_lines[i:i+4]
        for j,line in enumerate(stanza):
            if j: rendered.append(".")
            rendered.append(line)
    (args.out/"pulls.txt").write_text(chr(10).join(rendered)+chr(10),encoding="utf-8")
    manifest={
      "experiment":"two_hopper_two_document_word_rhyme_pull","algorithm_version":"0.1.0","seed":args.seed,
      "selected_hoppers":selected_hoppers,
      "selected_documents":[{"hopper":h,"path":d["path"],"json_segments":[{"field_path":seg["field_path"],"character_count":len(seg["text"])} for seg in d["segments"]]} for h,d in zip(selected_hoppers,docs)],\n      "json_handling":{"mode":args.json_mode,"structured_mode":"recursively extract string-valued JSON leaves; property names, numbers, booleans, and punctuation are not rhyme text; each string value is tokenized independently and context never crosses JSON fields","raw_mode":"treat JSON/JSONL source as ordinary text"},
      "shared_distinct_word_rhyme_class_count":len(shared),
      "random_pair_search_attempts":selection_attempts,
      "pair_search_policy":"up to 1000 random cross-hopper document pairs; stop at first pair with at least eight usable distinct-word rhyme classes, otherwise retain a pair with the largest count observed (ties randomized)",
      "selected_rhyme_classes":[list(k) for k in selected],
      "phonetic_source":"CMU Pronouncing Dictionary via cmudict; first pronunciation variant",
      "rhyme_definition":"whole-word rhyme: phoneme sequence from the last stressed vowel nucleus through the word ending; if no stressed vowel is marked, use the final vowel nucleus; lexical stress digits removed; onset excluded",
      "identity_rule":"words with identical normalized spellings are never accepted as a rhyme pair, even when their pronunciations match",
      "token_definition":"non-underscore, non-whitespace units; underscore is a word boundary for rhyme matching and six-unit context extraction",\n      "provenance":"each structured JSON occurrence records its JSON Pointer-like source_field; excerpts are confined to a single string-valued leaf",
      "extraction":"six preceding underscore/whitespace-delimited units plus the complete rhyme-bearing unit, sliced from original source text",
      "line_order":"Doc1_A, Doc1_B, Doc2_A, Doc2_B per stanza; period-only lines separate adjacent pulls; === alone separates four-line stanzas",
      "post_compile_formatting":"remove quotation marks; normalize spaces around punctuation and brackets; replace underscores with hyphens","line_trace":trace,"fallback_lines":fallback,"source_lines":lines,"lines":compiled_lines,
      "limitations":["English CMU dictionary coverage only; out-of-vocabulary words are not candidates.","Only the first CMU pronunciation variant is used.","Whole-word rhyme keys are based on CMU phonemes; non-identical spelling is required, but homophones with different spellings can rhyme.","If fewer than eight distinct shared rhyme classes are available, remaining lines are random seven-token excerpts.","Underscores are treated as word boundaries for matching and context counting, then rendered as hyphens after compilation."]
    }
    (args.out/"pull_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"selected_hoppers":selected_hoppers,"documents":[d["path"] for d in docs],"shared_distinct_word_rhyme_classes":len(shared),"selected_classes":len(selected),"fallback_lines":len(fallback),"output":str(args.out)}))
if __name__=="__main__":main()
