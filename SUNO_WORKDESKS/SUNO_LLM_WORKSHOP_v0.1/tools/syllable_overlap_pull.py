#!/usr/bin/env python3
"""Random two-hopper, two-document syllable-rhyme pull. All selection is coded."""
from __future__ import annotations
import argparse, json, random, re, sys
from pathlib import Path

TEXT_EXTENSIONS={".txt",".md",".markdown",".csv",".tsv",".json",".jsonl",".yaml",".yml",".toml",".ini",".cfg",".xml",".html",".htm",".rst",".log"}
EXCLUDED={"NO-PULL_REF_HOPPER"}
SKIP={".ds_store","thumbs.db","desktop.ini","gitignore.txt"}
MAX_BYTES=25*1024*1024
TOKEN_RE=re.compile(r"\S+")
WORD_RE=re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
VOWELS={"AA","AE","AH","AO","AW","AY","EH","ER","EY","IH","IY","OW","OY","UH","UW"}

def load_docs(corpus):
    docs_by_hopper={}
    for hd in sorted(p for p in corpus.iterdir() if p.is_dir() and p.name not in EXCLUDED):
        docs=[]
        for p in sorted(hd.rglob("*")):
            if not p.is_file() or p.name.lower() in SKIP: continue
            try:
                if p.stat().st_size>MAX_BYTES: continue
                if p.suffix.lower() in TEXT_EXTENSIONS:
                    raw=p.read_text(encoding="utf-8-sig")
                else:
                    raw=p.stem.replace("_"," ").replace("-"," ")
            except (OSError,UnicodeError): continue
            if raw.strip():
                docs.append({"path":p.relative_to(corpus).as_posix(),"text":raw})
        if docs: docs_by_hopper[hd.name]=docs
    return docs_by_hopper

def syllable_parts(word, cmu, hyphenator):
    """Return approximate orthographic syllable pieces aligned by syllable count to CMU."""
    key=word.lower().replace("’","'")
    variants=cmu.get(key)
    if not variants: return []
    phones=variants[0]
    nuclei=[i for i,ph in enumerate(phones) if ph[:2] in VOWELS]
    if not nuclei: return []
    # CMU syllable rhyme key: stressed vowel nucleus through the end of this syllable.
    phone_groups=[]
    for j,start in enumerate(nuclei):
        end=nuclei[j+1] if j+1<len(nuclei) else len(phones)
        group=phones[start:end]
        # Strip lexical stress; keep segment sequence.
        norm=tuple(re.sub(r"[012]$","",ph) for ph in group)
        phone_groups.append(norm)
    pieces=hyphenator.inserted(word).split("-")
    if len(pieces)!=len(phone_groups):
        # No guessed grapheme alignment: use whole token as visible endpoint,
        # but preserve the phonological syllable identity in manifest.
        return [(word, group, False) for group in phone_groups]
    return [(piece,group,True) for piece,group in zip(pieces,phone_groups)]

def collect_occurrences(text, cmu, hyphenator):
    tokens=list(TOKEN_RE.finditer(text))
    occurrences={}
    for ti,m in enumerate(tokens):
        raw=m.group()
        wm=WORD_RE.search(raw)
        if not wm: continue
        word=wm.group()
        parts=syllable_parts(word,cmu,hyphenator)
        for si,(piece,phones,aligned) in enumerate(parts):
            if len(phones)<2: continue
            # Exact phonological rhyme key from vowel nucleus through syllable coda.
            rhyme=phones
            # Build preceding six whitespace-delimited strings and this syllable.
            prefix=tokens[max(0,ti-6):ti]
            lead=[x.group() for x in prefix]
            # Preserve punctuation attached to the source token when the full
            # token is emitted; internal orthographic piece is used only when aligned.
            endpoint=piece if aligned else raw
            if aligned:
                endpoint=raw[:wm.start()]+piece
            line=" ".join(lead+[endpoint])
            occurrences.setdefault(rhyme,[]).append({
                "line":line,"token_index":ti,"syllable_index":si,
                "source_token":raw,"syllable_text":piece,
                "phonemes":list(phones),"orthographic_alignment":aligned,
                "char_span":[m.start(),m.end()]
            })
    return occurrences

def pick_occurrence(occ,rng,used_positions):
    eligible=[x for x in occ if (x["token_index"],x["syllable_index"]) not in used_positions]
    if not eligible: eligible=occ
    chosen=rng.choice(eligible)
    used_positions.add((chosen["token_index"],chosen["syllable_index"]))
    return chosen

def random_seven_tokens(text,rng):
    toks=[m.group() for m in TOKEN_RE.finditer(text)]
    if not toks: return ""
    if len(toks)<=7: return " ".join(toks)
    i=rng.randrange(0,len(toks)-6)
    return " ".join(toks[i:i+7])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--corpus",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--seed",type=int,required=True)
    args=ap.parse_args()
    try:
        import cmudict, pyphen
    except ImportError as e:
        raise SystemExit("DEPENDENCY_MISSING: install cmudict and pyphen") from e
    rng=random.Random(args.seed)
    corpus=args.corpus.resolve()
    hoppers=load_docs(corpus)
    if len(hoppers)<2: raise SystemExit("Need at least two eligible hoppers.")
    hopper_names=sorted(hoppers)
    chosen_hoppers=rng.sample(hopper_names,2)
    chosen_docs=[]
    for h in chosen_hoppers:
        chosen_docs.append(rng.choice(hoppers[h]))
    cmu=cmudict.dict()
    hyphenator=pyphen.Pyphen(lang="en_US")
    occ=[collect_occurrences(d["text"],cmu,hyphenator) for d in chosen_docs]
    shared=sorted(set(occ[0]) & set(occ[1]),key=lambda x:tuple(x))
    # Prefer variety: sample distinct shared rhyme keys without replacement.
    rng.shuffle(shared)
    selected_keys=shared[:8]
    used=[set(),set()]
    lines=[]
    trace=[]
    for block in range(4):
        pair=selected_keys[block*2:block*2+2]
        if len(pair)<2: break
        kA,kB=pair
        a1=pick_occurrence(occ[0][kA],rng,used[0])
        b1=pick_occurrence(occ[0][kB],rng,used[0])
        a2=pick_occurrence(occ[1][kA],rng,used[1])
        b2=pick_occurrence(occ[1][kB],rng,used[1])
        for label,item,key in [("doc1_A",a1,kA),("doc1_B",b1,kB),("doc2_A",a2,kA),("doc2_B",b2,kB)]:
            lines.append(item["line"])
            trace.append({"line_number":len(lines),"slot":label,"rhyme_phonemes":list(key),**item})
    fallback=[]
    while len(lines)<16:
        di=rng.randrange(2)
        line=random_seven_tokens(chosen_docs[di]["text"],rng)
        lines.append(line)
        fallback.append({"line_number":len(lines),"document_index":di+1,"line":line,"reason":"insufficient distinct shared rhyme classes or occurrences"})
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"pulls.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
    manifest={
      "experiment":"two_hopper_two_document_syllable_rhyme_pull",
      "algorithm_version":"0.1.0",
      "seed":args.seed,
      "selected_hoppers":chosen_hoppers,
      "selected_documents":[{"hopper":h,"path":d["path"]} for h,d in zip(chosen_hoppers,chosen_docs)],
      "document_pair_shared_rhyme_class_count":len(shared),
      "selected_distinct_rhyme_classes":[list(k) for k in selected_keys],
      "phonetic_source":"CMU Pronouncing Dictionary via cmudict; first pronunciation variant",
      "syllable_alignment":"pyphen en_US orthographic segmentation aligned to CMU syllables only when syllable counts agree; otherwise whole source token is emitted and orthographic_alignment=false",
      "rhyme_definition":"phoneme sequence from syllable vowel nucleus through syllable coda; stress digits removed; onset excluded",
      "token_definition":"whitespace-delimited nonempty strings; punctuation retained",
      "extraction":"six preceding whitespace tokens plus rhyme-bearing syllable endpoint; extraction may cross sentence and paragraph boundaries",
      "line_order":"Doc1_A, Doc1_B, Doc2_A, Doc2_B per block",
      "line_trace":trace,
      "fallback_lines":fallback,
      "lines":lines,
      "limitations":["English CMU dictionary coverage only; out-of-vocabulary tokens are not phonetic candidates.","pyphen spelling boundaries are approximate and are emitted as syllable pieces only when their count agrees with CMU syllable count.","Only the first CMU pronunciation is used.","If fewer than eight distinct shared rhyme classes are available, remaining lines use random seven-token excerpts."]
    }
    (args.out/"pull_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"selected_hoppers":chosen_hoppers,"documents":[d["path"] for d in chosen_docs],"shared_rhyme_classes":len(shared),"selected_classes":len(selected_keys),"fallback_lines":len(fallback),"output":str(args.out)},ensure_ascii=False))
if __name__=="__main__": main()
