# Turkish Voice Quality

Does auditing labels actually improve the model, and by how much?

This experiment measures the value of a label quality audit on Turkish voice data, the core claim behind LabelWise.

## The loop

1. Start with labeled Turkish voice data as it comes, noisy labels included.
2. Train a small speech model and measure error rate on a fixed held out test set with trusted labels.
3. Audit the training labels the LabelWise way: AI pre labels, vetted linguists check, wrong labels get fixed.
4. Train again on the audited labels. Same model, same settings, same test set.
5. The improvement between the two runs is the value of the audit, in one number.

## Data

Mozilla Common Voice Scripted Speech 28.0 Turkish, CC0. It ships with 121,681 validated clips and 5,089 invalidated clips, so the first phase can simulate the audit loop with community validated labels before any real labeling effort. The second phase audits a slice for real.

## Controls

Same model and training settings in both runs. The held out test set is fixed before training starts and never trained on. The only difference between the two runs is the audited labels, so any gain can be attributed to the audit and not to tuning.

## Week one

Download a small validated slice, log clip counts, duration, and speaker overlap, and hold out the fixed test set. That alone shows whether the data is usable before committing to a full training run.
