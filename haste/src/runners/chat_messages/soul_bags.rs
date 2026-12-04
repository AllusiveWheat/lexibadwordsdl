//! Attach the value of a newly spawned soul container to its victim's death.
use super::{Context, DeltaHeader, Entity, fkey_from_path, fxhash, info_account_id, user_info};
use crate::valveprotos::deadlock::CCitadelUserMsgCurrencyChanged;
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};

const SOUL_BAG: u64 = fxhash::hash_bytes(b"CCitadel_Pickup_SoulBag");
const ACTIVE: u64 = fkey_from_path(&["m_bActive"]);
const GOLD_REWARD: u64 = fkey_from_path(&["m_iGoldReward"]);
const LEGACY_PICKUP: u64 = fxhash::hash_bytes(b"CCitadelItemPunchableNeutralGold");
const LOOT_TYPE: u64 = fkey_from_path(&["m_eLootType"]);
const SOUL_CONTAINER: i32 = 2;
const CURRENCY_VALUE: u64 = fkey_from_path(&["m_nCurrencyValue"]);
const TEAM: u64 = fkey_from_path(&["m_iTeamNum"]);
const CREATED: u64 = fkey_from_path(&["m_flCreateTime"]);

struct Bag {
    team: Option<u8>,
    souls: Option<i32>,
}

#[derive(Default)]
pub(super) struct SoulBags {
    // Full packets can CREATE the same live entity again. A reused index has
    // a new creation time.
    last_creation: BTreeMap<i32, Option<u32>>,
    active_bags: BTreeSet<i32>,
    spawns: BTreeMap<i32, Vec<Bag>>,
    death_losses: BTreeMap<(i32, u32), i32>,
}

impl SoulBags {
    pub(super) fn observe(&mut self, tick: i32, delta: DeltaHeader, entity: &Entity) {
        let (team, amount_field) = match entity.serializer().serializer_name.hash {
            SOUL_BAG => {
                // A neutral bag is pooled: each inactive -> active transition is a
                // new drop, even when the entity index and creation time stay fixed.
                if delta == DeltaHeader::DELETE || entity.get_value(&ACTIVE) != Some(true) {
                    self.active_bags.remove(&entity.index());
                    return;
                }
                if delta == DeltaHeader::LEAVE || !self.active_bags.insert(entity.index()) {
                    return;
                }
                (None, GOLD_REWARD)
            }
            LEGACY_PICKUP => {
                if delta == DeltaHeader::DELETE {
                    self.last_creation.remove(&entity.index());
                    return;
                }
                if delta != DeltaHeader::CREATE
                    || entity.get_value(&LOOT_TYPE) != Some(SOUL_CONTAINER)
                {
                    return;
                }
                let created = entity.get_value::<f32>(&CREATED).map(f32::to_bits);
                if self.last_creation.insert(entity.index(), created) == Some(created) {
                    return;
                }
                (entity.get_value(&TEAM), CURRENCY_VALUE)
            }
            _ => return,
        };
        self.spawns.entry(tick).or_default().push(Bag {
            team,
            souls: entity.get_value::<i32>(&amount_field).filter(|&n| n >= 0),
        });
    }

    pub(super) fn currency_changed(&mut self, ctx: &Context, msg: CCitadelUserMsgCurrencyChanged) {
        // Currency 0, source 9 is the victim's death debit. Small debits can
        // produce no bag, so this only identifies the owner of an observed bag.
        if msg.currency_type == Some(0)
            && msg.currency_source == Some(9)
            && let Some(delta) = msg.delta.filter(|&n| n < 0).and_then(i32::checked_neg)
            && let Some(account) = msg
                .userid
                .and_then(|slot| user_info(ctx, slot))
                .as_ref()
                .and_then(info_account_id)
        {
            self.death_losses.insert((ctx.tick(), account), delta);
        }
    }

    pub(super) fn supported(ctx: &Context) -> bool {
        let Some(serializers) = ctx.serializers() else {
            return false;
        };
        let has_fields = |class, fields: &[u64]| {
            serializers.by_name_hash(class).is_some_and(|s| {
                fields
                    .iter()
                    .all(|key| s.fields.iter().any(|f| f.var_name.hash == *key))
            })
        };
        has_fields(SOUL_BAG, &[ACTIVE, GOLD_REWARD])
            || has_fields(LEGACY_PICKUP, &[LOOT_TYPE, CURRENCY_VALUE])
    }

    pub(super) fn attach(&self, events: &mut [Value], readable: bool) {
        for rows in events.chunk_by_mut(|a, b| a["tick"] == b["tick"]) {
            let mut deaths: Vec<_> = rows
                .iter_mut()
                .filter(|e| e["type"] == "player_death")
                .collect();
            let Some(first) = deaths.first() else {
                continue;
            };
            let tick = first["tick"].as_i64().unwrap() as i32;
            for death in &mut deaths {
                death["victim_dropped_souls"] = json!(readable.then_some(0));
            }
            if let Some(bags) = self.spawns.get(&tick) {
                self.assign(tick, &mut deaths, bags);
            }
        }
    }

    fn assign(&self, tick: i32, deaths: &mut [&mut Value], bags: &[Bag]) {
        for bag in bags {
            let mut candidates: Vec<_> = deaths
                .iter_mut()
                .filter(|e| {
                    let team = e["victim_team"].as_u64();
                    team.is_none() || bag.team.is_none() || team == bag.team.map(u64::from)
                })
                .collect();
            if candidates.len() > 1
                && let Some(souls) = bag.souls
            {
                let loss = |event: &Value| {
                    event["victim_account_id"]
                        .as_u64()
                        .and_then(|id| self.death_losses.get(&(tick, id as u32)))
                        .copied()
                };
                if candidates.iter().any(|e| loss(e) == Some(souls)) {
                    candidates.retain(|e| loss(e) == Some(souls));
                } else {
                    candidates.retain(|e| loss(e).is_none());
                }
            }
            if let [victim] = candidates.as_mut_slice() {
                let current = victim["victim_dropped_souls"].as_i64();
                victim["victim_dropped_souls"] =
                    json!(current.zip(bag.souls).map(|(a, b)| a + i64::from(b)));
            } else {
                for victim in candidates {
                    victim["victim_dropped_souls"] = Value::Null;
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_a_spawned_bag_contributes_to_its_victims_death() {
        let mut tracker = SoulBags::default();
        tracker.death_losses.insert((10, 42), 51); // Lost on death without spawning a bag.
        tracker.death_losses.insert((11, 42), 257);
        tracker.spawns.insert(
            11,
            vec![Bag {
                team: Some(2),
                souls: Some(257),
            }],
        );
        let death = |tick, account| {
            json!({
                "type": "player_death", "tick": tick, "victim_account_id": account, "victim_team": 2
            })
        };
        let mut events = [
            death(10, 42),
            death(11, 43),
            json!({"type":"objective_death","tick":11}),
            death(11, 42),
        ];
        tracker.attach(&mut events, true);
        assert_eq!(events[0]["victim_dropped_souls"], 0);
        assert_eq!(events[1]["victim_dropped_souls"], 0);
        assert!(events[2].get("victim_dropped_souls").is_none());
        assert_eq!(events[3]["victim_dropped_souls"], 257);

        tracker.death_losses.clear();
        tracker.attach(&mut events, true);
        assert_eq!(events[1]["victim_dropped_souls"], Value::Null);
        assert_eq!(events[3]["victim_dropped_souls"], Value::Null);
    }
}
