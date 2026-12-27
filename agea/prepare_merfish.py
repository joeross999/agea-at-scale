from __future__ import annotations

from abc_atlas_access.abc_atlas_cache.abc_project_cache import AbcProjectCache

from .merfish import MerfishConfig

MANIFEST = "releases/20261130/manifest.json"
DIRECTORY, DIRECTORY_CCF = "MERFISH-C57BL6J-638850", "MERFISH-C57BL6J-638850-CCF"


def main() -> None:
    config = MerfishConfig()
    cache = AbcProjectCache.from_cache_dir(config.raw_dir / "data" / "abc_atlas")
    cache.load_manifest(MANIFEST)

    expression = cache.get_file_path(directory=DIRECTORY, file_name="C57BL6J-638850/raw")
    print("expression matrix:", expression)

    cells = cache.get_metadata_dataframe(directory=DIRECTORY_CCF, file_name="cell_metadata_with_parcellation_annotation",
                                         dtype={"cell_label": str}).set_index("cell_label")
    out = config.raw_dir / config.cell_table_file
    out.parent.mkdir(parents=True, exist_ok=True)
    cells[list(config.cell_columns)].to_parquet(out)
    print("wrote", out, "with", len(cells), "cells")


if __name__ == "__main__":
    main()
