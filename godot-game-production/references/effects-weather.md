# Event effects and weather in Godot

Use after selecting a production style and an interaction owner. Keep the
gameplay result identical when presentation is hidden or its pool is full.
A spark never awards damage. A visible projectile is not evidence of contact.

## Start with the cause

| Signal | Placement and clock | Counterexample |
| --- | --- | --- |
| Foot lands after a swing | Use sole contact, support normal and **local** surface at touchdown. Scatter dust on dry ground or a spreading ring with droplets in water. | A planted foot at rest, a step beneath cover, a dry island in rain. |
| Cutting stroke | Sample both sides of the intended ribbon from the evaluated weapon every physics tick. | Stop mid-stroke, teleport either endpoint, swap hands, start a new swing. |
| First solid contact | Use the swept surface point and incoming normal from [combat](3d/combat-animation.md). Aim sparks out of metal. Let them drift independently of the moving target. | Near miss, cancelled attack, grazing re-entry, duplicate callbacks. |
| Spell | Distinguish tell, commit, release and expiry. Bind the tell to the caster and detach a released pulse in world space. Drive shader age from that instance. | Interrupt before release and confirm the tell clears without firing. |

Lock the spawn tick and origin before random styling. Keep a stable seed per
event and a separate weather stream. Use short bright cores, readable arcs
and longer low-opacity tails. Review at game size without debug labels.
Check that action, hand, hazard and target remain legible during overlap.

## Reusable sample

Copy [effect_stream.gd](../scripts/effect_stream.gd) into the project. Allocate
one stream per independent trail. Advance weather only on its designated stream.
The helper handles event admission, expiry, wind and emission counts. The
project owns collisions, weather simulation, pooling, drawing and shaders.

```gdscript
var fx = preload("res://effect_stream.gd").new(10, 0.55, 24)

func publish(tick, stroke, base, tip, rain_rate, wind, accepted):
    if not fx.step(tick, stroke, base, tip, rain_rate, wind):
        push_error("Invalid effect tick")
        return
    if not accepted.is_empty():
        if not fx.impact(accepted.attack, accepted.point, 28):
            push_warning("Contact effect rejected")
    # Submit other events, then consume the read-only outputs on this tick.
```

- Start at tick zero. Supply consecutive integer simulation ticks including
  holds. Reject gaps. Restart a new instance on a full clock reset. Clear
  render buffers and live particles with it. Treat arrays and records as
  borrowed read-only data until the next update.
- Pass a rising nonnegative stroke ID throughout the active ribbon, including
  the contact tick. Use -1 outside it. Cancel before processing late contacts.
  On normal completion let a short tail decay if desired, or terminate the
  ribbon. Already committed bursts live for their own duration. Require a
  fresh stroke after interruption. Do not turn a rejected duplicate into a
  new event. Skip zero-length or stationary triangles and clear the **drawn**
  mesh on an empty or one-sample frame. Discard history on discontinuities
  even if the owner reuses the node.
- Positions share world space. For CanvasItem use Vector3(x,y,0) and convert
  to canvas-local only when drawing. Choose a travel bound in those units
  above maximum legitimate endpoint motion per tick and below a reset jump.
  A bound for metres will usually fail in pixels. For 3D project through the
  active camera or use world meshes with depth tests. Check occlusion when
  projecting into 2D. Never project a point behind the camera.
- Call burst(lane, serial, point, life) for other accepted starts, using a
  small fixed set of StringName lanes and increasing IDs per lane. The name
  impact is reserved. False means no burst was added. Log rejected events,
  distinguish invalid data from exhaustion, and budget high-priority slots.
  In active, age is tick minus event.tick and the record expires at age life.
  Life is in ticks. Recycle downstream lights, decals and audio separately.

## Weather that can stop

Use rates in drops per physics tick (0 to 65535, fractional input allowed).
Consume births exactly once. Zero clears emission carry. Choose the emitter
capacity using peak rate times flight lifetime. Record any drop or recycling.
The helper eases wind by 10% of the remaining gap per tick. Use a fixed
cadence or convert the coefficient for another clock. Integrate live drops
under changing wind. Computing positions as age times the latest velocity
teleports the cloud. Align rain slant, impacts and flags to the same field.
Keep streaks above the surface, suppress indoor births and handle the roof
when a level includes shelter. Wetness and puddles may persist independently.
Compare calm, ramp, peak, reversal, stop and the final particle's expiry.

## Prove the path

1. Replay identical motion with and without each effect. Match seeds, poses,
   camera, exposure and tick count. Inspect small crops before, at and after
   contact, cancellation, changed wind and final cleanup. Check both render
   pixels and live counts. A cleared event list can leave a stale ribbon.
2. Repeat a full cycle. Bound maximum segment length, concurrent instances,
   trails and rain separately. Check original baseline after the longest tail.
   Test wrong or duplicate contacts, skipped ticks, truncated evidence and a
   frozen emitter. Refuse partial final phases.
3. Run a second setup with changed units, timing, emitter or target. Save
   a movie separately from two [real window runs](../scripts/window_pacing.py).
   Include first visible emissions and peak overdraw in the measured interval.
   If a loading screen primes MultiMesh bounds or shader pipelines, prepare
   the same instances before fixed-step capture. Reset the generator, IDs,
   particle arrays, visible counts and random seed in both paths. Check draw
   and primitive counts at the first drop and ripple as well as on the plateau.
   A matching simulation log cannot rule out an unsubmitted first instance.
   Report cold-start behavior separately from a warmed run.
