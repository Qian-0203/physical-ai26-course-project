"""Correct stale episode file pointers in a temporary view of r123b@8d7522b."""
from pathlib import Path
import shutil
import pyarrow as pa
import pyarrow.parquet as pq

src = Path("datasets/Qian0203/cup_stacking_r123b")
dst = Path("datasets/Cody/r123b_view")
rel = Path("meta/episodes/chunk-000/file-000.parquet")
assert list((src / "meta/episodes").rglob("*.parquet")) == [src / rel]
table = pq.read_table(src / rel)
assert table["episode_index"].to_pylist() == list(range(538))
assert sum(table["length"].to_pylist()) == 327468
assert set(table["meta/episodes/chunk_index"].to_pylist()) == {0}
col = "meta/episodes/file_index"
assert set(table[col].to_pylist()) == {0, 1, 2}
table = table.set_column(table.schema.get_field_index(col), table.schema.field(col),
                         pa.array([0]*538, type=table[col].type))
dst.mkdir()
for folder in ("videos", "data"):
    (dst / folder).symlink_to((src / folder).resolve(), target_is_directory=True)
shutil.copytree(src / "meta", dst / "meta", ignore=shutil.ignore_patterns("episodes"))
(dst / rel).parent.mkdir(parents=True)
pq.write_table(table, dst / rel)
