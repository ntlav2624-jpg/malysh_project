# Observer Field v0.3 Robustness Passport

## Status

- implementation: new hypothesis
- recovered heritage: no
- canonical integration: no
- decision authority: no
- automatic execution: no
- canonical write: no

## Experiment design

- states: 3
- populations: 3
- seeds: 3
- bandwidths: 5
- modes per case: 5

The field-effect metrics have 27 unique combinations:

3 states x 3 populations x 3 seeds.

Each field configuration is evaluated with 5 clustering bandwidths,
giving 135 cluster-scale evaluations and 675 mode summaries.

Bandwidth changes clustering but does not independently regenerate the
observer field.

## Main measured result

Across the tested parameter grid:

D > A > G

where:

- D is system requirement effect;
- A is external salience effect;
- G is communication effect.

This ordering is a property of the current implementation and parameter
amplitudes. It is not claimed as a universal law.

## Nonlinear residual

The combined mode differs from the additive prediction.

The linear control residual is zero.

The current implementation uses nonlinear softmax normalization, so the
nonzero interaction residual must not be interpreted as a new physical
law.

## Clustering limitation

Cluster count depends strongly on bandwidth. A single cluster count is
not treated as an invariant.

The relevant object is the multi-scale cluster profile.

## Next required tests

1. Equal-norm interventions for D, A and G.
2. Null interventions.
3. Permutation controls.
4. Adversarial communication.
5. Minority-cluster persistence across scales.
6. Field convergence as observer count increases.
