# GaliCar

Ridesharing matchmaking app built in Django for students of the same high school who want to go to a party (or school event) together. In rural Italy, public transport stops after a certain hour and not everyone has a car, so students with a car can post their route and students without one can find someone passing nearby and coordinate in real-time chat.

I used a simple ellipse algorithm to avoid paying for the Google Maps API for precise routes.

Written 2020, clean up commits in 2026.

## Matching Algorithm

When a student searches for a ride (`mappa/views.py`), candidate routes are filtered in three stages:

1. **Date:** matches routes scheduled for that exact `data` or recurring on that day of the week (`giorni`).
2. **Departure time:** keeps routes whose `orario_partenza` falls within $[\text{ora} - \Delta t,\; \text{ora} + \Delta t]$.
3. **Detour geometry (`e_contenuto`):** checks whether picking up or dropping off the rider keeps the driver's extra distance within $\Delta$ km.

### Local km Projection

Because every trip happens inside the same province (around 42°N latitude in central Italy), coordinates $(\phi, \lambda)$ are converted directly to local kilometers using a flat tangent-plane approximation:

$$x = \phi \cdot 111.073\text{ km/deg}, \qquad y = \lambda \cdot 82.851\text{ km/deg}$$

Within a ~30 km radius this introduces less than 0.5% error compared to Haversine distance while staying $O(1)$ per route with no external API calls.

### The Ellipse Condition

Given Driver **A** driving from start $A$ to destination $D$ (e.g. a party) and another student at point $P$ who wants to reach the same destination, the extra detour required to pick up $P$ on the way is:

$$\Delta(P) = d(A, P) + d(P, D) - d(A, D)$$

where $d(\cdot, \cdot)$ is Euclidean distance in local km. A student at $P$ matches Driver **A** if and only if:

$$d(A, P) + d(P, D) \le d(A, D) + \Delta$$

Geometrically, the set of all points $P$ satisfying this inequality is an **ellipse with foci at $A$ and $D$**, semi-major axis $a = \frac{d(A, D) + \Delta}{2}$, and semi-minor axis $b = \sqrt{a^2 - \left(\frac{d(A, D)}{2}\right)^2}$.

Unlike a fixed-width corridor, the ellipse naturally tapers near $A$ and $D$ (going backwards past the start or destination immediately costs double the distance) and widens near the midpoint where a mild lateral deviation adds little total length.

### Example: Students A, B, and C

Suppose **Student A** has a car and is driving from **Corciano** to a party in **Assisi** with a detour budget of $\Delta = 5\text{ km}$:

- **Direct route ($A \to D$):** $d(A, D) = 28.3\text{ km}$
- **Student B** lives in **Ponte Felcino**, slightly north of the corridor:
  $$d(A, B) + d(B, D) = 12.6 + 17.2 = 29.8\text{ km} \implies \Delta(B) = +1.5\text{ km} \le 5\text{ km} \quad (\text{match})$$
- **Student C** lives south in **Deruta**, outside the ellipse:
  $$d(A, C) + d(C, D) = 19.6 + 19.2 = 38.8\text{ km} \implies \Delta(C) = +10.5\text{ km} > 5\text{ km} \quad (\text{no match})$$

![Ellipse matchmaking on rural Umbria roads](docs/map_matching.png)

![Tangent-plane ellipse geometry and detour cost field](docs/ellipse_geometry.png)

### Tradeoffs

- **Zero API cost & fast:** runs in constant time per candidate route in pure Python without calling a routing engine.
- **Approximation limits:** straight-line distance ignores road detours (hills, rivers, one-way roads), and testing pickup and dropoff ellipses independently does not enforce travel direction when both endpoints differ from $A$ and $D$.
