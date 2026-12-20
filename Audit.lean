import Init
import Init.Omega
set_option maxRecDepth 65536
set_option maxHeartbeats 0

def slots : List Nat := [0,1,2,3,4,5]
def guardNbr (j : Nat) : List Nat :=
  match j with
  | 0 => [3,4] | 1 => [2] | 2 => [1] | 3 => [0] | 4 => [0] | _ => []
def place (j : Nat) : Nat := 10^(5-j)
def hue (s j : Nat) : Nat := (s / place j) % 10
def put (s j c : Nat) : Nat := s+c*place j
def cap (s : Nat) := slots.foldl (fun m j => max m (hue s j)) 0
def blanks (s : Nat) := slots.filter (fun j => hue s j == 0)
def allowed (s j c : Nat) : Bool := c > 0 && (guardNbr j).all (fun k => hue s k != c)
def choices (s j : Nat) : List Nat := (List.range (cap s+2)).filter (allowed s j)
def greedy (s j : Nat) := (choices s j).head!
def balanced (s : Nat) : Bool :=
  slots.all (fun j =>
    let c := hue s j
    c == 0 || hue s 4 == c || hue s 5 == c ||
      ((hue s 0 == c || hue s 1 == c) && (hue s 2 == c || hue s 3 == c)))
def greedyRows : List (Nat × List (Nat × Nat)) :=
  [(0,[(0,2),(1,3),(2,0),(3,1),(4,1),(5,0)]),
   (101000,[(1,3),(3,1),(4,1),(5,4)]), (121200,[(4,5),(5,4)]),
   (121020,[(3,5),(5,3)]),(101021,[(1,3),(3,1)]),
   (10100,[(0,2),(2,0),(4,5),(5,4)]),(212100,[(4,5),(5,4)]),
   (10111,[(0,2),(2,0)]),(10010,[(0,2),(2,0),(3,5),(5,3)]),
   (212010,[(3,5),(5,3)]),(100001,[(1,4),(2,4),(3,4),(4,1)]),
   (110021,[(2,3),(3,2)]),(100221,[(1,2),(2,1)])]
def terminal : List Nat := [121221,212111,112221]
def verifyGreedy : Bool := greedyRows.all (fun (s,rs) =>
  balanced s && rs.map Prod.fst == blanks s &&
  rs.all (fun (j,k) =>
    let t := put s j (greedy s j)
    let u := put t k (greedy t k)
    hue t k == 0 && balanced u && ((greedyRows.map Prod.fst).contains u || terminal.contains u)))
def ordinaryRows : List (Nat × Nat × Nat) :=
  [(0,4,1),(10010,3,2),(10212,2,2),(1010,1,2),(21210,5,1),(21012,0,3),
   (110,2,1),(1111,0,2),(1112,0,3),(11,1,2),(20211,2,1),
   (12,3,2),(20212,2,1),(1212,0,3),(2212,0,3)]
def verifyOrdinary : Bool := ordinaryRows.all (fun (s,j,c) =>
  balanced s && hue s j == 0 && (choices s j).contains c &&
  let t := put s j c
  (blanks t).all (fun k => (choices t k).all (fun d =>
    let u := put t k d
    !balanced u || (ordinaryRows.map Prod.fst).contains u)))
theorem greedy_strategy_certificate : verifyGreedy = true := by decide
theorem ordinary_strategy_certificate : verifyOrdinary = true := by decide
theorem greedy_obligations : (greedyRows.map (fun x => x.2.length)).foldl (· + ·) 0 = 38 := by decide
theorem ordinary_rows : ordinaryRows.length = 15 := by decide
theorem guard_terminals_complete : terminal.all (fun s => blanks s == [] && cap s == 2) = true := by decide
theorem singleton_count_bound (n k r w : Nat) (h : r ≤ w) (g : 2*k ≤ n+r) :
    2*k ≤ n+w := by omega
#print axioms greedy_strategy_certificate
#print axioms ordinary_strategy_certificate
#print axioms greedy_obligations
#print axioms ordinary_rows
#print axioms guard_terminals_complete
#print axioms singleton_count_bound

-- If both guards exceed 1, all lower colors above 1 must occur
-- in their common crown neighborhood, which excludes both guard colors.
theorem common_neighbors (a b : Nat) (right : Nat → Prop)
    (ha : 1 < a) (hb : 1 < b)
    (na : ¬right a) (nb : ¬right b)
    (fa : ∀ p, 1 < p → p < a → right p)
    (fb : ∀ p, 1 < p → p < b → right p) : a = b := by
  have h₁ : ¬ a < b := fun h => na (fb a ha h)
  have h₂ : ¬ b < a := fun h => nb (fa b hb h)
  omega

theorem finish_budget (t r : Nat) (ht : 2 ≤ t) (hr : r+t ≤ 7) :
    t+2+(r+1) ≤ 10 ∧ t+1+2*r+1 ≤ 14 := by omega

theorem untouched (n j : Nat) (hn : 11 ≤ n) (hj : j ≤ 10) :
    1 ≤ n-j ∧ (j < 10 → 2 ≤ n-j) := by omega

theorem terminal_colors : terminal.all (fun s =>
    balanced s && (slots.map (hue s)).contains 1 &&
    (slots.map (hue s)).contains 2) = true := by decide

#print axioms common_neighbors
#print axioms finish_budget
#print axioms untouched
#print axioms terminal_colors
