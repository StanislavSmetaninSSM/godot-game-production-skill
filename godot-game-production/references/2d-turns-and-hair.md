# Smooth 2D turns and painted hair

Use inside the current art direction. Start with the existing [body check](2d-body-motion.md). A figure can have a different pose on every tick while the face, sleeve or boot flips in a single frame. Inspect at game scale, with the final costume and camera.

## Break each turn into arcs

1. Keep the failing take and the action clock. Mark the two profiles, intermediate views and the front or back crossing. Test each direction separately, both the turn with a pause and the uninterrupted change. Split at reversals. Label intentional holds separately.
2. Make a strip of the **actual drawings in time order**. Match scale and register the skull, neck base, ear, nose and hairline. Check the overlap of the cheek, far eye and ear. Track jewellery around the head. Supply new painted views when a feature must disappear. Avoid swapping the whole actor at a facing threshold, cross-fading two faces or counting mirrored copies as intermediate angles. Keep the approved profile. Budget distinct views for the fastest visible arc. Space drawings by angle and screen displacement, then check exposure length in ticks.
3. Stage attention, head, ribcage, pelvis and stepping feet on offset clocks. Preserve support and reach. Rotate a lifted shoe through the intermediate views around its ankle. Measure the toe in the final drawing. Keep the near and far limbs identifiable through the passing pose. Check both sides of every order change at single-frame speed.
4. A cloak can obscure a sleeve gradually. Move a real occluding edge across it, with matching texture coordinates. Exchange layers only under a verified overlap. Inspect difference crops on either side of that tick for a whole hand, sleeve, buckle or hem appearing at once. Test with the cover removed too. See [contact checks](character-contacts.md).

## Give hair a shape before simulating it

- Follow the approved silhouette, line weight, value groups, light and curl rhythm. In a painted style draw separate locks with a full root, a light-facing plane, a shadow, changing width, a narrowing tip and a few fine strands. A flat triangular strip remains a diagnostic. Keep the reference length and number of locks. Check at the actual output size against dark and light surfaces.
- Place each root under an opaque **hair** patch in the final head pose. Test each view on the source scalp, without counting the lock itself. Verify colour and attachment visually since an opaque cheek can also pass an alpha test. Keep the root in the same anatomical spot when mirroring. Keep the strands clear of the eye, the hand and the wrong side of the collar.
- Give each lock a different rest curve and response. Advance its [chain](secondary-motion.md) once per simulation step. Preserve its history on an ordinary turn. Carry the texture on a smooth curve using local normals and sufficient subdivisions. Avoid hard corners, inverted triangles, ruler-straight spikes, identical swinging rods or wind strong enough to detach the roots. Check tips during reversal, wind-down and across the loop seam.

For a painted **wavy** lock, also check the rest shape with `inspect_curl` from the same helper. Sample a single isolated, upright lock across several equally spaced rows from the full root to near the tip. For each row record the mean X of opaque pixels, their count and the 90th minus 10th percentile of their luminance (0–255). Exclude transparent pixels. The helper checks the centre swing relative to the first width, the tip-to-root width ratio and minimum paint contrast. Choose these limits against the approved silhouette at its intended scale. Test a straight tapered strip, a constant-width curl and flat paint separately. Use the rendered lock too, since a texture can be missing or compressed on its mesh. These shape checks do not apply to straight hair, flat fills or a different design.

## Test a bad take as well as a good one

Use [turn_2d.py](../scripts/turn_2d.py) with a zero-based trace. Choose the required sequence from the planned drawings **before** observing the take. Each view field records the actual displayed integer drawing ID, independent of rotation or mirroring. Do not infer IDs by rounding a requested angle. An ordered set must include both endpoints and at least one intermediate. For each lock in stable order record root x/y, sampled underlying alpha in 0–255 and tip x/y. Use one pixel coordinate system. Calibrate limits by asset size and tick rate.

```python
from turn_2d import inspect_arc

result = inspect_arc(rows, 12, 47, {"head": [0, 1, 2, 3, 4, 5, 6]},
                     locks=2, min_alpha=220, max_tip_step=12, max_exposure=8)
```

Set max_exposure to the planned maximum consecutive samples per drawing on the active arc, including endpoints. Exclude intended holds from that window. Without a cap the checker reports durations only. A correct list packed into the final few ticks after a long freeze should fail the timed test.

Use the reverse list for the return. Check shoes on their own windows. Exercise controls with a held profile that flips while the legs move, skipped or reversed drawings, a transparent socket and a jumping tip. All must fail. A pass cannot detect poorly drawn views or uneven timing. Compare the previous and new peak frame changes in registered head, shoulder and boot crops. Inspect the worst ticks and their neighbours. Review the actual video at 1× and stepped or slowed without optical interpolation. Record live draw intervals separately.

When feet change view, check what enters the boot, including at the exact rear pose. Verify the back rim, fabric and near lip for each leg using [character contacts](character-contacts.md). A smooth change between drawings can still expose an empty shaft.
