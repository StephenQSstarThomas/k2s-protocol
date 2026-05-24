# MadGraph5_aMC@NLO Reference

Distilled reference for running MadGraph5. Grounded in the project knowledge body
and the MadGraph wiki.

## Basics

- Official site: http://madgraph.phys.ucl.ac.be
- Download: https://launchpad.net/mg5amcnlo/+download
- Wiki: https://cp3.irmp.ucl.ac.be/projects/madgraph/
- Bugs / questions: https://launchpad.net/mg5amcnlo

## Install

```bash
wget https://launchpad.net/mg5amcnlo/3.0/3.6.x/+download/MG5_aMC_v3.6.6.tar.gz
tar -xzpvf MG5_aMC_v3.6.6.tar.gz
cd MG5_aMC_v3_6_6
./bin/mg5_aMC          # starting the CLI confirms a working install
```

Optional PATH (Linux):

```bash
echo 'export PATH="$HOME/opt/MG5_aMC_v3_6_6/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
mg5_aMC
```

## Install Pythia8 / Delphes (from inside mg5_aMC)

```text
mg5_aMC
install pythia8     # accept the LHAPDF prompt if offered
install Delphes
```

## Run flow

```text
import model <modelname>     # e.g. sm, or a custom UFO directory
generate <process>          # e.g. p p > e+ e-
output <project_dir>        # creates the project directory
launch                      # generates events from the cards
```

The same commands can live in a script run with `mg5_aMC script.dat`.

## The `launch` state machine

After `launch`, MadGraph presents interactive menus. Drive them with the
`launch` command lines:

1. First menu: toggle add-ons (`shower=Pythia8`, `detector=Delphes`); close with
   `done`.
2. Second menu: edit cards via `set <block> <code> <value>`, `set nevents N`,
   `set ebeam1/2 E`; close with `done`.

Use exactly the number of `done` lines that match the menus you opened. An extra
or missing `done` desynchronizes the state machine and the run can fail or silently
ignore later commands.

## Important files (under `<project_dir>/`)

| Path | Meaning |
|---|---|
| `Cards/proc_card_mg5.dat` | process + output path settings |
| `Cards/param_card.dat` | SM + BSM masses and couplings |
| `Cards/param_card_default.dat` | backup of param_card (usually inactive) |
| `Cards/run_card.dat` | collider energy, cuts, nevents |
| `Cards/run_card_default.dat` | backup of run_card (usually inactive) |
| `Events/run_XX/unweighted_events.lhe.gz` | generated events |
| `Events/run_XX/run_XX_tag_1_banner.txt` | run parameters/metadata |

## Sources

- MadGraph wiki and tutorials: https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/MGTutorial
- Project knowledge body, section "2. MadGraph" (install, run flow, important
  files tables).
