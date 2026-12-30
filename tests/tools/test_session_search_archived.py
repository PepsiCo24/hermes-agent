"""Archived sessions stay available by ID even when omitted from discovery."""

import json

from hermes_constants import get_hermes_home
from persistence_assembly import open_persistence, profile_scope
from tests.fixtures.storage_seed import seed_messages, seed_session
from tools.session_search_tool import session_search


def test_archive_scope_covers_titles_and_messages_but_allows_direct_reads(tmp_path):
    with open_persistence(profile_scope(home=tmp_path), eager=True) as db:
        seed_session(db, "old", "cli", title="Retired roadmap")
        seed_messages(db, "old", {"role": "user", "content": "silverneedle obsolete plan"})
        db.sessions.set_archived("old", True)
        seed_session(db, "new", "cli")
        seed_messages(db, "new", {"role": "user", "content": "silverneedle active plan"})

        def found(query):
            payload = json.loads(session_search(query=query, persistence=db))
            return {hit["session_id"] for hit in payload["results"]}

        assert found("silverneedle") == {"old", "new"}
        assert found("Retired roadmap") == {"old"}
        (get_hermes_home() / "config.yaml").write_text("session_search:\n  exclude_archived: true\n")
        assert found("silverneedle") == {"new"}
        assert found("Retired roadmap") == set()
        assert "obsolete plan" in session_search(session_id="old", persistence=db)
