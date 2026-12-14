# Discover a requirement

Start with the [feature brief](../feature-brief.md). Keep one authoritative issue or REQ-NNN document per outcome. Link its revision to the work order.

1. Read existing decisions, [vocabulary](../../DOMAIN.md) and implementation. Resolve factual questions from those sources first.
2. Ask the owner one material question at a time. Offer a proposed answer and explain what changes if it is wrong. Follow dependencies until the actor, business rule, permissions, data owner, exceptions and explicit exclusions are clear.
3. Record each assumption, evidence, owner and unresolved conflict. Specify performance, recovery, privacy and cost constraints where relevant.
4. Give every criterion an ID, fixture, action and observable result. Include failure, retry and forbidden paths. Check consistency with other requirements. Keep affected tasks blocked while a material ambiguity remains.

For example, if a membership expires during an invitation retry, who may still approve it? Record the answer as a rule, an allowed example and a denied example.

[Grill with docs](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs)
