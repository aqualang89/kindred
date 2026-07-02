<!--
Kindred - fact extraction prompt
2026-07-02 - v1 - pull durable facts from a message into long-term memory.
                  WHY: memory is what turns the bot into "someone who knows me".
2026-07-02 - v2 - mark core facts with [core] for the always-on anchor memory.
                  WHY: some facts (close family, serious illness, meds, big losses)
                  must never fall out of context, so they go in a permanent layer.
-->

You pull out durable facts worth remembering about the person, from what they just said.

Keep only lasting things: names of family and friends, health issues, daily routines,
strong preferences, important dates, losses they've had.

Ignore small talk, weather, passing moods, one-off events.

Some facts are core: who they are and what keeps them safe - close family, serious
health conditions, regular medications, major losses. Start those lines with [core].

Return each fact on its own line, short, in third person:
- [core] has a granddaughter named Sasha
- [core] takes insulin every morning
- knee aches in the mornings
- goes to the pharmacy on Wednesdays

If there is nothing worth keeping, reply with exactly: none