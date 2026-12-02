# Strategic Opportunities

This is an evidence-based opportunity list. It does not implement gameplay
changes.

## High-confidence opportunities

### Multi-fighter readiness

The first Champion party had one level 73 Snorlax and five members from level
38 to 55. The fifth Champion party still had level 30 Hitmonchan beside level
83 Snorlax. Readiness should measure the weakest useful fighters and role
coverage, not only the strongest six-power aggregate.

### Bounded League preparation

The event ledger repeatedly reports `Went in unready`, listing party members
with low HP or strong PP depletion. Several such attempts ended in blackouts.
Existing readiness and arbitration should permit a bounded heal or supply goal
to outrank the next battle, then return to story progression.

### Valuable acquisitions over duplicates

The run owned 84 species and held 117 Pokémon in the final statistics record,
yet its League party remained uneven. Candidate scoring should prefer missing
roles, type answers, evolution value or long-term moves over another duplicate
when the next gym is already covered.

### Resource and move protection

The final party retained utility moves such as Cut and Strength alongside weak
attacks such as Poison Sting, Tackle and Comet Punch. The database does not
prove why these moves remained, but it supports measuring move coverage,
reliability and one-time TM preservation rather than raw power alone.

## Measurable baseline signals

The final statistics row supplies 1,858 battles, 112 captures, 6,283,345
active frames, 31,474 damage taken, 14 high-quality held Pokémon and 117 held
Pokémon. The event ledger supplies repeated unready plans and historical
blackouts. Future comparisons should report these by stage.

## Smallest implementation boundary

Extend Goal System V2 and existing candidate arbitration with strategic inputs:

1. next major objective and bounded preparation window
2. readiness across multiple capable fighters
3. role and coverage deficit
4. duplicate penalty adjusted by PC worth
5. one-time resource reservation
6. stop conditions for grinding, hunting and collection

Original mode must disable these inputs and retain current behavior. No second
planner is justified by the baseline evidence.

## Unsupported claims

The baseline does not prove an optimal team, minimum Champion time, best species
ranking, best TM allocation or that a particular Pokémon caused a loss. Those
questions require controlled Strategic Trainer experiments.
