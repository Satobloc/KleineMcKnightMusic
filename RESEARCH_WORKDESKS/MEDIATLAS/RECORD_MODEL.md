# Record Model (Provisional)

This is a light starting model, not a fixed ontology or a required database schema. Add, split, combine, or discard record types as the research requires.

## Source record

A source record describes an item consulted or identified.

Suggested fields:
- stable source ID;
- title in original language and, where useful, translated title;
- author, creator, publisher, broadcaster, platform, or institution;
- publication date and access date;
- URL, DOI, archive identifier, or physical reference;
- original language/script;
- source type and geographic/community scope;
- relevant excerpt or concise source-grounded description;
- claims or observations supported;
- rights, access, and preservation notes;
- reliability limitations and provenance.

## Environment record

Describes a media environment or community at a chosen scale. It may represent a city, region, language community, institution, platform ecosystem, national system, diaspora network, or another useful unit.

Suggested fields:
- stable environment ID and chosen name;
- scope and boundary rationale;
- languages and varieties;
- communities and relevant internal diversity;
- production and media institutions;
- distribution vectors and platforms;
- access conditions and barriers;
- known connections;
- evidence and source links;
- uncertainties, exclusions, and competing descriptions.

## Pathway record

Describes a possible or evidenced connection between environments.

Suggested fields:
- stable pathway ID;
- origin and destination environment IDs (allow multiple or changing endpoints);
- mechanism or intermediary;
- directionality and asymmetry;
- material or audiences involved;
- time period;
- access, institutional, economic, political, linguistic, or cultural barriers;
- evidence status;
- observed examples and counterexamples.

## Traffic/circulation case

Describes a concrete item or phenomenon moving between environments.

Suggested fields:
- stable case ID;
- item/phenomenon and original form;
- origin, destinations, and intermediaries;
- chronology where known;
- transformations and local reinterpretations;
- evidence for distribution, consumption, participation, or integration;
- evidence links and linked source records;
- failed or partial crossings;
- alternative explanations and unresolved questions.

## Field note

Captures exploratory observations, search leads, local terms, candidate phenomena, or questions not yet ready for a more structured record.

## Process record

Describes a bounded research operation: question, scope, languages, queries, tools, source types, dates, outputs, failures, and limitations.

## Identity and links

Use stable IDs that are human-readable, for example `SRC-0001`, `ENV-0001`, `PATH-0001`, and `CASE-0001`. IDs identify records, not truth or confidence. A record can link to many others. Avoid encoding a speculative classification into an ID.

Do not force every source or observation into all fields. Use blank, unknown, not applicable, or a brief explanation rather than inventing values.
