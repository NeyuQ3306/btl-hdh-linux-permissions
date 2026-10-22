# Peer manual replay on Vuong VM

Source blocks: PR #11 Phong, PR #12 Viet, main W1-Q; exact refs in metadata.txt.
Fresh fixture set required. Existing-env mode verifies the W1-Q marker/identities
and refuses existing scenario fixtures; it never recreates accounts or deletes data.
result.csv starts NOT_RUN and must be classified from the real transcript and snapshots
by the reviewer, including errors and incomplete cases. It is not a finished verdict.
metadata records local HEAD plus dirty status and source hashes; do not call HEAD clean
unless the recorded Git state actually was clean. No teammate PASS is copied here.
