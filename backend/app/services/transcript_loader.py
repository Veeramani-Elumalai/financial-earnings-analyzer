import os
import json
import logging
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional
import yaml
from pydantic import ValidationError

from app.models.transcript import TranscriptMetadata, TranscriptDocument
from app.utils.text_cleaner import clean_transcript_text

logger = logging.getLogger(__name__)


def parse_frontmatter(content: str) -> Tuple[Dict[str, Any], str]:
    """
    Extracts YAML frontmatter delimited by '---' from markdown content.
    Returns (metadata_dict, body_text).
    """
    content_stripped = content.lstrip()
    if content_stripped.startswith("---"):
        parts = content_stripped.split("---", 2)
        if len(parts) >= 3:
            try:
                metadata = yaml.safe_load(parts[1]) or {}
                body = parts[2]
                return metadata, body
            except Exception as e:
                logger.warning(f"Failed to parse YAML frontmatter: {e}")
    return {}, content


class TranscriptLoaderService:
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(base_dir, "data", "transcripts")
        self.data_dir = Path(data_dir)

    def discover_files(self) -> List[Path]:
        """Finds all supported transcript files (.md, .txt, .json)."""
        if not self.data_dir.exists():
            logger.warning(f"Transcript directory {self.data_dir} does not exist.")
            return []
        
        supported_extensions = {".md", ".txt", ".json"}
        files = [
            p for p in self.data_dir.iterdir()
            if p.is_file() and p.suffix.lower() in supported_extensions
        ]
        return sorted(files)

    def load_file(self, file_path: Path) -> Optional[TranscriptDocument]:
        """Reads and parses a single transcript file into TranscriptDocument."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                raw_content = f.read()

            if not raw_content.strip():
                logger.warning(f"Skipping empty file: {file_path}")
                return None

            metadata_dict: Dict[str, Any] = {}
            body_text = raw_content

            if file_path.suffix.lower() == ".json":
                json_data = json.loads(raw_content)
                metadata_dict = json_data.get("metadata", json_data)
                body_text = json_data.get("raw_text", json_data.get("transcript", ""))
            elif file_path.suffix.lower() in {".md", ".txt"}:
                metadata_dict, body_text = parse_frontmatter(raw_content)

            # Check for companion .meta.json file if metadata was incomplete
            meta_file = file_path.with_suffix(".meta.json")
            if meta_file.exists():
                try:
                    with open(meta_file, "r", encoding="utf-8") as mf:
                        companion_meta = json.load(mf)
                        metadata_dict.update(companion_meta)
                except Exception as ex:
                    logger.warning(f"Could not read companion meta file {meta_file}: {ex}")

            # Fallback transcript_id if missing
            if "transcript_id" not in metadata_dict and "ticker" in metadata_dict and "quarter" in metadata_dict and "year" in metadata_dict:
                metadata_dict["transcript_id"] = f"{metadata_dict['ticker']}_{metadata_dict['quarter']}_{metadata_dict['year']}"
            elif "transcript_id" not in metadata_dict:
                metadata_dict["transcript_id"] = file_path.stem

            metadata = TranscriptMetadata(**metadata_dict)
            cleaned_body = clean_transcript_text(body_text)

            return TranscriptDocument(
                metadata=metadata,
                raw_text=cleaned_body,
                file_path=str(file_path)
            )

        except ValidationError as ve:
            logger.error(f"Metadata validation error in file {file_path}: {ve}")
            return None
        except Exception as e:
            logger.error(f"Error loading transcript file {file_path}: {e}")
            return None

    def load_all_transcripts(self) -> List[TranscriptDocument]:
        """Loads and validates all transcript files found in transcript directory."""
        files = self.discover_files()
        documents = []
        for file_path in files:
            doc = self.load_file(file_path)
            if doc:
                documents.append(doc)
        return documents
