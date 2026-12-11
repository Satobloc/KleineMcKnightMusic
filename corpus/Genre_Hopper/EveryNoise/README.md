# Every Noise genre-map source data

`enao-genres-latest.csv` is copied byte-for-byte from the
`master` branch of
[Satobloc/NATHAN_MCKNIGHT_everynoise_spotify-genre-map](https://github.com/Satobloc/NATHAN_MCKNIGHT_everynoise_spotify-genre-map),
source file `enao-genres-latest.csv`.

- Source blob SHA-1: `4cd1621c6fb507ef4642db8992d3d75cf6b19275`
- CSV columns: `genre, preview_url, preview_track, color, top, left, font_size, run_date`
- Snapshot date recorded in the source rows: `20230504`

The CSV is retained as a structured source, not flattened into genre-name text.
Coordinate values are source map positions. The sampler normalizes them for
relative selection and pairing; it does not treat them as a formal genre taxonomy.

The `preview_url` and `preview_track` fields are preserved as source references
and metadata. The sampler does not download or redistribute audio previews.
