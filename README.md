# CAWS-IBM research data and code

**A two-sided tip correction for cut-cell simulations of acoustic loading on inclined rigid plates**

This repository contains the data and code for manuscript version 35. The five archives contain the numerical histories, reference solutions, implementations and analysis scripts. The `v35/` directory contains the inputs and code for Fig. 8 and the comparisons in Section 5.4. These analyses use the saved Cartesian force histories and do not require new wave simulations.

The study compares two tip corrections, the initial one-flank control and CAWS-IBM. Their mean direct errors are nearly equal at P = 640. For the eight additional orientations of the tangential pulse, the ratio of mean errors after second-order extrapolation from P = 320 and 640 is 12.1 (control divided by CAWS-IBM). The cut-element comparisons use a common bilinear space without singular tip functions. They do not rank schemes with different tip enrichments.

## Files

Extract the ZIP files into the **same empty directory**. They provide distinct files under the common path `CAWS-IBM/analysis/`. Use archives 01–03 for the controls in the abstract and Table 4. Include the v35 directory for Fig. 8 and the comparisons below. Download all five for the pressure and wall-load checks.

| File | Contents |
| --- | --- |
| `01-development.zip` | Six development and control batches and two twelve-shift batches for Fig. 5(b) in `samples/waves_*.npz` |
| `02-force.zip` | Reference integrals, force samples, input configurations, timing and convergence tables, analysis scripts and the main comparison codes for P = 640 |
| `03-controls.zip` | Matched corrections, translations, sensitivity to fitting radius, controls with no tip correction, marker spacing, parity and endpoint checks, and the additional stability records |
| `04-pressure.zip` | Pressure fields and traces at selected times, the even-response diagnostic and consistency checks |
| `05-wall.zip` | Double-precision pressure jumps, chord intervals, normal force histories and the reduction for Fig. 2(a,b) |
| `v35/` | Figure 8 source, plotted samples, comparison script, per-orientation errors and exponents |
| `SHA256SUMS` | SHA-256 checksums for the five ZIP files, this README and v35 files |

## Recompute the main statistics

Use Python 3.11 with NumPy. The optional continuum and endpoint checks also use SciPy. The saved wave simulations used an Apple M2 Ultra with Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and Apple Clang 21. The separate archive verification used Python 3.11.10, NumPy 1.24.2 and SciPy 1.9.3. Keep Python assertions enabled. Run from a directory containing the downloaded files. The commands use a fresh working copy because several scripts write their results alongside the archived numerical summaries.

```bash
set -e
shasum -a 256 -c SHA256SUMS
mkdir extracted
for z in 01-development.zip 02-force.zip 03-controls.zip 04-pressure.zip 05-wall.zip
do
    unzip -q "$z" -d extracted
done
cp -R extracted/CAWS-IBM/analysis analysis-run
cd analysis-run
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3.11 -B stats.py
python3.11 -B tcheck.py
python3.11 -B slide.py
python3.11 -B finecheck.py
python3.11 -B crosscheck25.py
python3.11 -B check_controls.py
```

On Linux, `sha256sum -c SHA256SUMS` is an alternative checksum command. Use the entire download for the checksum and extraction example above. For the reduced download, select the checksum lines for 01–03 and omit 04 and 05 from the extraction loop. The check below requires 03 even if the first five Python commands finish successfully.

### Controls in the abstract and Table 4

From `analysis-run`, run `python3.11 -B check_controls.py` to reproduce the two comparisons. This command is included above. It runs both reductions shown here and then checks the stability records. To inspect the reductions separately, use

```bash
(cd solo5 && python3.11 -B metrics.py)
(cd paired && python3.11 -B summary26.py)
```

* **Abstract, 24 development placements, P = 160 to 320.** Compare `q_sd` in `solo5/summary.json` (S5, one flank, 0.2325385) with the T21 method in `paired/archive/summary26.csv` (group T21, scope all, both flanks, 0.0449147). Both corrections fit the same five fields. The separate one-flank control S2 fits two singular modes. Its mean order is 1.999 and its standard deviation is 0.5617307.
* **Table 4, eight additional orientations.** In `paired/archive/summary26.csv` use group Ttest, scope all and methods S2 and CA. CA denotes CAWS-IBM. In the 160–320 row, read `coarse_pct_mean`, `fine_pct_mean` and `q_sd`. The 320–640 row gives `fine_pct_mean`, `q_min`, `q_max`, `q_sd`, `R2_min`, `R2_max` and `ext2_pct_mean`. The corresponding per-orientation results are in `paired/archive/pairs26.csv`.

| Method | P = 160 (%) | P = 320 (%) | P = 640 (%) | q₂ range | SD₁ | SD₂ | R₂ range | Ext. (%) |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: |
| S2 | 0.022047 | 0.005466 | 0.001170 | 1.842–2.897 | 0.534 | 0.356 | 0.868–2.469 | 0.0008472 |
| CA | 0.019722 | 0.004777 | 0.001145 | 2.034–2.093 | 0.038 | 0.021 | 1.032–1.089 | 0.0000703 |

The ratio of the unrounded S2 and CA mean errors is 1.02 at P = 640 and 12.1 after second-order extrapolation from P = 320 and 640. These two methods differ in the flanks, fields and candidate radii used for the correction. S2 gave the smaller direct error in four of the eight orientations at P = 640.

### Figure 8 and Section 5.4

From the analysis-run folder after stats.py and tcheck.py, run the following commands. The last command requires pdfLaTeX with PGFPlots, standalone and newtx. Alternatively, to plot the supplied samples directly, run `pdflatex -halt-on-error ErrorHistory.tex` from the `v35/` directory.

```bash
python3.11 -B ../v35/reduce.py
cp ../v35/ErrorHistory.tex check35/
(cd check35 && pdflatex -halt-on-error ErrorHistory.tex)
```

The script writes to check35/. Compare its results to the supplied v35 files using numerical tolerances for differences between platforms. The 201 common times run from 0 to 5. Force errors are relative Euclidean norms over both Cartesian components and all times. Means give equal weight to each of eight orientations of T, with j = 1 and eta = 0.23.

* **Error histories.** In directions.csv, cosphi compares the two error vectors at P = 320 and 640. retained_pct is 100 times the error norm after second-order extrapolation divided by the direct error norm at P = 640. At (7,2) the one-flank control S2 has the most accurate estimate of its own fine-grid error among its eight cases. Extrapolation leaves 96.8% of that error for S2 and 6.9% for CAWS-IBM. S2.dat and CA.dat contain time, one quarter of the coarse normal error, and the fine normal error, in units of 10^-5 times the RMS reference force. The figure displays the interval from 1 to 3.5. The annotations use all 201 samples.
* **Different grid pairs.** For CAWS-IBM, compare ext2_160_320_pct and direct640_pct in directions.csv. In all eight rows the coarser pair gives a smaller error after second-order extrapolation. The ratio of the two means, direct divided by extrapolated, is 4.76787. The 12.1 ratio calculated from the unrounded means underlying Table 4 compares two methods on the same pair of grids.
* **Prescribed order.** In exponents.csv, d1_pct and d2_pct are the mean relative errors in percent after first- and second-order extrapolation on P = 320 and 640. The four bilinear cut-element methods each have a smaller mean for d = 1. The last column counts orientations with smaller error at d = 1. The individual results come from results/t_pairs.csv.
* **Summary.** The keys crossgrid and same_pair in summary.json refer to the two ratios above. Keys ending in excess give 100 times (R2 - 1) for the plotted orientation. The labels in the figure are generated from the unrounded data.

### Stability checks at P = 20

`check_controls.py` reads the eight additional orientations in `paired/inputs/config_Ttest.json` and checks the four rows marked `additional` in `data/limits.csv`. The individual records in `stability/newCA_spectra.csv` and `stability/newCA_time.csv` give a minimum critical Courant number of 0.707146339 for CAWS-IBM. All eight cases completed 20,000 steps at 0.7071 and exceeded the growth threshold in 588–674 steps at 0.7072. The file `data/stress21.csv` concerns the original placements.

`stability/newB_spectra.csv` and `stability/newB_time.csv` cover the inertial boundary method. The column `r` gives the target marker spacing in grid units. B uses 1.2, D uses 1/1.2 and B05 uses 0.5. The check compares the spectral and time-integration summaries with the archived per-case records. It does not repeat the eigensolves or the time integrations.

### What to check

* **Development placements.** `stats.py` checks 222 comparison histories and 508 development and control histories. In `data/summary21.csv`, batches T and T21 denote the one-flank two-mode control S2 and CAWS-IBM. Over 24 placements at P = 160 and 320, the population standard deviation of the observed order decreases from 0.561731 to 0.044915. The fine-grid error increases in 10 placements, recorded as `larger` in `results/stats.json`.
* **Additional orientations.** `tcheck.py` compares 122 earlier-level replays and adds 61 histories at P = 640, including translations and the aligned control. For the eight T orientations, see `results/t_extension_summary.csv`. CAWS-IBM orders on the 320–640 pair range from 2.034 to 2.093. The ratio of estimated to measured error ranges from 1.032 to 1.089. `crosscheck25.py` checks the same three-level comparisons by scalar summation.
* **Tangential translations in Fig. 5(b).** `slide.py` reads `samples/waves_Tslide20.npz` and `samples/waves_Tslide21.npz` for the one-flank two-field control and the two-sided five-field method, respectively. Both files come from the original translation sweep for (a,b) = (5,3), eta = 0.49 and P = 160. Each contains j = 0 through 11, including the j = 0 case also tested in the development study. The matching `data/config_Tslide*.json` files give the inputs in key order. The script uses columns 18 and 19 of Y (zero-based) for both Cartesian components, computes the relative vector error and multiplies it by P squared. It compares all 24 results with the plotted values in `data/slide21.csv` and writes `results/slide_recomputed.csv`. The values in this panel are scaled fractions.
* **Incident pulse.** `finecheck.py` processes 52 histories over four levels, including an aligned control. For the two C orientations, see `results/extension_summary.csv`. The CAWS-IBM mean relative error decreases from 0.0803% at P = 320 to 0.01995% at P = 640.

### Data conventions

P is the inverse grid spacing. Each force history used in the convergence analysis has 201 samples from 0 to 5 in increments of 0.025. The two components describe the force exerted by the plate on the fluid. The scalar reference forces in `data/force_T.npz` and `data/reference.npz` are multiplied by the unit normal obtained from (a,b). The error norm uses both components at all times. `pct` denotes the relative error in percent, `order` is the base-two logarithm of the coarse-to-fine error ratio, and `R2` divides the norm of the force difference by three times the measured fine-grid error norm. The reported standard deviations divide by the number of placements.

In the comparison tables T denotes the tangential pulse on eight additional orientations, C the incident pulse on two orientations, and L six translations at a fixed orientation. F and G are the corresponding aligned controls for T and C. Development and comparison sets have different labels. Several checks reuse the same histories.

| Method | Meaning |
| --- | --- |
| CA | CAWS-IBM |
| B | Inertial immersed boundary, target marker spacing 1.2h in the main comparison |
| M, K | Generalized eigenvalue stabilization of mass or stiffness |
| E | Eigenvalue stabilization of the mass matrix |
| J | Ghost penalty |
| FDTD | Aligned staggered finite differences |

## Additional checks

Run the following from `analysis-run` after the main analysis. The continuum programs regenerate the reference integrals. The other programs use stored numerical data. The pressure checks integrate sampled pressure jumps and compare the reconstructed loads with the archived histories.

```bash
python3.11 -B referenceC/verify.py
(cd holdout && python3.11 -B metrics.py)
(cd radius && python3.11 -B metrics.py)
(cd bare && python3.11 -B stats0.py)
(cd limits && python3.11 -B metrics.py)
(cd matched && python3.11 -B summary.py && python3.11 -B angles.py)
python3.11 -B parity26/parity.py
python3.11 -B extra_checks.py
(cd diagnostics && python3.11 -B reduce.py > rerun.json && python3.11 -B check.py rerun.json)
(cd clips && python3.11 -B scope.py)
python3.11 -B endcheck/endcheck.py --analysis . --paired paired/results --output endcheck
(cd contours && python3.11 -B verify.py)
(cd incident && python3.11 -B verify.py)
(cd even25 && python3.11 -B check.py)
python3.11 -B wall/verify.py --crosscheck
```

The wall module contains the two pressure jumps as functions of position and time. It recomputes the normal load at 401 times per pulse and generates the 800 spatial averages for each pressure map. See `wall/README.md` for the file layout, geometric checks and a standalone command.

The paired, holdout and matched folders contain their own saved inputs. See `paired/archive/summary26.csv` for the matched controls. S2, S4 and S5 refer to one-flank corrections with two, four and five fields. P2, T4 and T21 use both flanks. T21 is labeled CA in the comparison tables. `spacing/cases.csv` contains the denser marker tests. `results/times.csv` and `results/cost.csv` contain measured timings in seconds.

## Scope of the solver source

The `t640/` and `fine/` directories contain Python and C++17 implementations for the tangential and incident pulse comparisons at P = 640. The source includes the cut-cell and inertial boundary methods under `orig/`, cut-element assembly in `elem.py` and `strip.py`, and the aligned control in `aligned.cpp`. The configuration files are under `inputs/`. Each `extend.py` driver selects cases from those configurations.

To build the kernels in either directory with a configured C++17 toolchain, create `tmp/` and compile `aligned.cpp`, `march.cpp`, `orig/ca.cpp` and `orig/bi.cpp` into `tmp/aligned`, `tmp/march`, `tmp/ca` and `tmp/bi`, respectively. Keep assertions enabled. The high-resolution drivers skip existing output files and use POSIX multiprocessing. These drivers use up to 18 concurrent workers for T and 13 for C. Running them from scratch requires substantial memory and a separate copy with empty `results/` directories inside the corresponding solver folders.

The release checks covered the analysis commands above and compilation of these kernels. Full wave simulations were not rerun during packaging. The archive provides saved outputs for ancillary studies and does not include every historical simulation driver or movie rendering code. Numerical values may vary slightly across math libraries and platforms.

### Optional compiler check on macOS

From `analysis-run` on a Mac with Apple Clang and the macOS SDK installed, use the following commands. The check builds eight executables, imports both driver modules and leaves the stored wave histories untouched.

```bash
SDK=$(xcrun --show-sdk-path)
for d in fine t640
do
    (
        cd "$d"
        mkdir -p tmp
        for src in aligned.cpp march.cpp orig/ca.cpp orig/bi.cpp
        do
            clang++ -std=c++17 -O2 -isysroot "$SDK" -isystem "$SDK/usr/include/c++/v1" "$src" -o "tmp/$(basename "$src" .cpp)"
        done
        python3.11 -B -c "import extend, run, elem, strip"
    )
done
```

## Verification at additional orientations

The extended direct-solve check in Appendix B.3 is tabulated in `lu_comparison.csv`. At P = 20, relative is the relative force-history discrepancy between the production update and the direct LU check. load_rel records the relative discrepancy in load integration and condM the mass matrix condition number estimate. The check reuses the same cut matrices. Two GEVS-K runs exceeded the original 1e-8 tolerance. The script extra_checks.py summarizes all 40 stored comparisons and calculates the median scaled even response at P = 320. It does not repeat the LU solves.
