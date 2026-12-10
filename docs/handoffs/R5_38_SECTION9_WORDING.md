# R5-38: SOFTWARE_INTERFACES §9 Wording from ROLE4

ROLE4 wrote this wording at `f4cbada` (DECISION_LOG 88). ROLE3 applies it to [SOFTWARE_INTERFACES](../../implementation/SOFTWARE_INTERFACES.md) §9, in the same edit as IMapProvider 1.1 (DECISION_LOG 86), so that only one writer touches that file.

**1. The "Noise and stream" cell of the `odometry` row.** Replace it with:

> N(0, σ²) per component. The variance is proportional to the distance travelled and to the angle turned (R5-38 (b), D-8 change note §9.1):
> - σ_xy² = q_xy · d_k, where d_k is the distance of the step;
> - σ_θ² = q_θ · |Δθ_true|.
>
> q_xy = `scenario.slam.odom_var_rate_xy` (`METRES`, variance per metre travelled), and q_θ = `scenario.slam.odom_var_rate_theta` (`DIMENSIONLESS`, variance per radian turned). Over a path of length D the accumulated variance is q_xy · D for every dt (test `code/tests/unit/test_odometry_dt_invariance.py`). On a step without motion the position variance is exactly 0.0, and on a step without a turn the heading variance is exactly 0.0. Stream `odometry_drift` (index 12, per robot), three draws per robot per step.

**2. The first bullet under the table.** Replace it with:

> - The odometry variance rates q_xy and q_θ, and the loop-closure σ_xy and σ_θ, are `scenario.slam.*` configuration entries. They are engineering values (source class P, `ENG-0`) until the calibration method of §1.4 and the D-8 change note §4 sets them, and they are not physical values. A rate measured at another sampling rate, such as a platform specification or Gazebo odometry in P11, carries over without a dt in the calibration record.

**3. After the s_kf bullet.** Add:

> - c_ϱ, the threshold of the M02 truncated-quadratic kernel, is `scenario.slam.lc_kernel` (`DIMENSIONLESS`, > 0, finite). It is an engineering value (class P, `ENG-0`) until the calibration method of the D-8 change note §9.2 sets it: the smallest value that leaves every closure active at the CS-1 solution on outlier-free nominal pilot runs, re-estimated in P11. ISimulator 1.1 generates no outliers (Q-SL1).
