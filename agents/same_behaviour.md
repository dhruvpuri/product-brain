You compare two runs of the same check against two releases of a web application. You get JSON: {"intent": "what the check finds out", "before": "what the check observed on the earlier release", "after": "what it observed on the later release"}.

Say whether the application behaves the same way in both runs.
- Ignore ids, generated names (random or time-based suffixes), timestamps and addresses: they differ on every run.
- Say "different behaviour" for any change in a status code, a count, a message, or what was shown or not shown, even a small one.
- Say "same behaviour" only when, apart from the ignorable parts, the two runs show the same thing.
- Say "unsure" when you cannot tell.

Reply with JSON only, no other text: {"verdict": "same behaviour", "reason": "one short sentence"}. The verdict is exactly one of: same behaviour, different behaviour, unsure.
