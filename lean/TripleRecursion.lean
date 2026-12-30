import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace TripleRecursion

noncomputable def C (x : ℝ) : ℝ := x*(x-1)/2
noncomputable def H (b j : ℝ) : ℝ := b*j+C j
noncomputable def A (b q f : ℝ) : ℝ := q*C b+b*C q+C f+q*f

theorem rowGrowth (b j : ℝ) : H (b-1) j=H b j-j := by unfold H; ring

theorem strictHalving (b j s t : ℝ) (hj : 0 < j) (hs : H b j ≤ s)
    (ht : t ≤ H (b-1) j) : 2*t < s+t := by
  linarith only [hj,hs,ht,rowGrowth b j]

theorem contacts (b t s v w : ℝ) :
    (b-1)*s+v+(b-2)*t+w+3*t=(b-1)*(s+t)+v+2*t+w := by ring

theorem rectangleSame (b q f : ℝ) :
    A (b+1) q (f-q)-A b q f=q*(b-f) := by unfold A C; ring

theorem rectangleDrop (b q f : ℝ) :
    A (b+1) (q-1) (f+b+1-q)-A b q f=(b-q)*f := by unfold A C; ring

theorem rectangleStrip (b q f : ℝ) :
    C b+((q-1)*b+f)+A b (q-1) f=A b q f := by unfold A C; ring

theorem rowCount (B a : ℝ) :
    a*C B+C a*(B-a+1)+C (B-a)+2*a*(B-a) =
    (a+1)*C B+C (a+1)*(B-(a+1)+1) := by unfold C; ring

theorem columnEntry (B i a : ℝ) :
    a*C B+C a*(B-a+1)+i*(a*B-C a)=
    a*C B+(C a+i*a)*B-C a*(a-1+i) := by ring

theorem pairCorrection (x y : ℝ) :
    C x*y+C y*x=x*y*(x+y-2)/2 := by unfold C; ring

theorem residualBound (x t : ℝ) (ht : 0 ≤ t) :
    C x-t*x ≤ C (x-t) := by
  unfold C
  linarith only [ht,mul_nonneg ht ht]

theorem partialCovered (i a q x : ℝ) (h : i+a ≤ q) (hx : 0 ≤ x) :
    C x+(2*a+i)*x ≤ 2*q*x+C x-(q-a)*x := by
  linarith only [mul_le_mul_of_nonneg_right h hx]

theorem fullDifference (p z q B a w R c : ℝ)
    (hc : R=C q-p-z) (hw : w=C q-p+a)
    (h : C q*(q-1)-c ≤ 2*q*(C q-p)) :
    q*C B+(p+z+a)*B-c+2*q*a -
      (q*C B+C q*(B-q+1)+2*q*w) ≤ (a-R)*B := by
  rw [hc,hw]
  linarith only [h]

theorem wide (Q T h z Z R : ℝ) (hq : Q=T+h) (ht : 1 < T)
    (lo : (T-1)*h ≤ R) (hi : Z ≤ Q*(T-1)/2) (hz : z ≤ Z) (beat : R < z) :
    h < T := by
  by_contra! hbad
  have hh := mul_le_mul_of_nonneg_right hbad (show 0 ≤ T-1 by linarith)
  rw [hq] at hi
  linarith only [lo,hi,hz,beat,hh]

theorem noNearTie (h z Z R : ℝ) (lo : h*h ≤ R) (hi : Z ≤ C (h+1)+C h)
    (hz : z ≤ Z) (beat : R < z) : False := by
  unfold C at hi
  linarith only [lo,hi,hz,beat]

theorem enough (B T h z s : ℝ) (hb : 0 ≤ B) (hh : 0 ≤ h)
    (ht : h+2 ≤ T) (hz : (T-1)*h < z) (hs : T*B+z-C h ≤ s) :
    H B (h+1) ≤ s := by
  unfold H
  unfold C at *
  linarith only [hs,hz,hb,hh,mul_le_mul_of_nonneg_right ht hb,
    mul_le_mul_of_nonneg_right ht hh]

theorem smaller (B h : ℝ) (hh : 0 ≤ h) :
    h*(B-1)+(B-1)+C h ≤ H (B-1) (h+1) := by
  unfold H C
  linarith only [hh]

theorem complement (x v m n : ℝ) :
    x+3*(n-3)*(v-2*m)/2+3*(n-3)*(2*m-v)/2=x := by ring

end TripleRecursion

#print axioms TripleRecursion.rowGrowth
#print axioms TripleRecursion.strictHalving
#print axioms TripleRecursion.contacts
#print axioms TripleRecursion.rectangleSame
#print axioms TripleRecursion.rectangleDrop
#print axioms TripleRecursion.rectangleStrip
#print axioms TripleRecursion.rowCount
#print axioms TripleRecursion.columnEntry
#print axioms TripleRecursion.pairCorrection
#print axioms TripleRecursion.residualBound
#print axioms TripleRecursion.partialCovered
#print axioms TripleRecursion.fullDifference
#print axioms TripleRecursion.wide
#print axioms TripleRecursion.noNearTie
#print axioms TripleRecursion.enough
#print axioms TripleRecursion.smaller
#print axioms TripleRecursion.complement
