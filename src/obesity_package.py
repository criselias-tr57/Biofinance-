"""Crea y comprueba un ZIP autocontenido del módulo de obesidad."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "SHA256SUMS.txt"
MASTER_INVENTORY = Path("reports/master_file_inventory.csv")
ARCHIVE_NAME = "BioFinance_Obesidad_Final.zip"
FILES = (
    "README.md", "requirements.txt",
    "data/epidemiology/obesity_who_ncd_bmi_30a_raw_2026-05-27.json",
    "data/epidemiology/obesity_who.csv",
    "data/epidemiology/obesity_who_global_1980_2024.csv",
    "data/epidemiology/obesity_wof.csv",
    "data/epidemiology/who_2024_originals/BEFA58B_ALL_LATEST.csv",
    "data/epidemiology/who_2024_originals/be2beee_20240603_0.xlsx",
    "docs/CONTEXT.md", "docs/METHODOLOGY.md", "docs/DECISIONS.md",
    "docs/sources/obesity_sources.md", "docs/sources/obesity_methodology.md",
    "docs/sources/obesity_bibliography.md",
    "src/obesity_data.py", "src/obesity_models.py", "src/obesity_report.py",
    "src/obesity_validation.py", "src/obesity_package.py",
    "tests/test_obesity_models.py", "tests/test_obesity_validation.py",
    "reports/obesity/parametros.csv", "reports/obesity/metricas.csv",
    "reports/obesity/residuos.csv", "reports/obesity/proyecciones.csv",
    "reports/obesity/ajustes_y_proyecciones.png", "reports/obesity/residuos.png",
    "reports/obesity/derivadas.png", "reports/obesity/obesity_backtesting.csv",
    "reports/obesity/obesity_backtesting_residuals.csv",
    "reports/obesity/obesity_projection_horizons.csv",
    "reports/obesity/obesity_backtesting_report.md", "reports/obesity/obesity_validation_report.md",
    "reports/obesity/obesity_backtesting_errors.png", "reports/obesity/obesity_backtesting_residuals.png",
    "reports/obesity/obesity_projection_horizons.png",
)


def hash_file(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def manifest_text(root: Path) -> str:
    return "".join(f"{hash_file(root / path)}  {path}\n" for path in sorted(FILES))


def verify_manifest(root: Path) -> None:
    expected = manifest_text(root)
    actual = (root / MANIFEST).read_text(encoding="utf-8")
    if (root / MASTER_INVENTORY).is_file():
        if not set(expected.splitlines()).issubset(actual.splitlines()):
            raise ValueError("Los archivos de obesidad difieren del manifiesto maestro.")
        return
    if expected != actual:
        raise ValueError("El contenido del módulo difiere del manifiesto SHA-256.")


def verify_archive(archive_path: Path, hashes: dict[str, str]) -> None:
    with ZipFile(archive_path) as archive:
        damaged = archive.testzip()
        if damaged is not None:
            raise ValueError(f"Falló la comprobación CRC del archivo {damaged}.")
        names = archive.namelist()
        if sorted(names) != sorted(hashes):
            raise ValueError("El inventario del ZIP difiere del inventario de obesidad.")
        for name, expected in hashes.items():
            with archive.open(name) as file:
                actual = hashlib.file_digest(file, "sha256").hexdigest()
            if actual != expected:
                raise ValueError(f"El contenido del ZIP difiere del original en {name}.")


def build_archive(root: Path, output: Path) -> None:
    if (root / MASTER_INVENTORY).is_file():
        raise ValueError("Usa el respaldo histórico de obesidad para generar un ZIP de ese módulo.")
    manifest = manifest_text(root)
    (root / MANIFEST).write_bytes(manifest.encode("utf-8"))
    hashes = {
        f"BioFinance/{path}": digest
        for digest, path in (line.split("  ", 1) for line in manifest.splitlines())
    }
    hashes[f"BioFinance/{MANIFEST}"] = hashlib.sha256(manifest.encode("utf-8")).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        candidate = Path(folder) / output.name
        with ZipFile(candidate, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted((*FILES, MANIFEST)):
                compression = ZIP_STORED if Path(path).suffix in (".xlsx", ".png") else ZIP_DEFLATED
                archive.write(root / path, f"BioFinance/{path}", compress_type=compression)
        verify_archive(candidate, hashes)
        candidate.replace(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Comprueba los archivos del manifiesto.")
    parser.add_argument("--output", type=Path, default=ROOT.parent / ARCHIVE_NAME, help="Destino del ZIP.")
    args = parser.parse_args()
    if args.verify:
        verify_manifest(ROOT)
        print(f"SHA-256 verificado para {len(FILES)} archivos.")
        return
    build_archive(ROOT, args.output)
    print(f"{args.output.resolve()} · {args.output.stat().st_size} bytes · {len(FILES) + 1} archivos")
    print(f"SHA-256 {hash_file(args.output)}")


if __name__ == "__main__":
    main()
