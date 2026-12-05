# Executive Summary

## What are we building?

Three identical ground robots that search an unknown city area for specific vehicles while building a shared map. No robot is the boss. Each robot learns from its own experience, decides for itself what is worth telling the others, judges how reliable the others are, and joins a group discussion only when it is worth the time.

## How does each robot think?

- **"How should I behave right now?"** Every few minutes a robot picks a *behaviour style* along four dials: how it explores, how much risk it accepts, how far ahead it plans, and how much it relies on teammates. A *contextual bandit* makes this choice. It is a simple learning method that tries styles and keeps the ones that work in similar situations.
- **"Where should I go next?"** Inside that style, a small *reinforcement-learning* value function scores each possible goal: an unexplored edge of the map, a vehicle to double-check, a teammate to help. These scores become bids in a **decentralised auction (CBBA)**, so two robots never chase the same goal.
- **Rewards.** A robot is rewarded mostly for what the *team* achieves, plus credit for what *only it* contributed. Racing a teammate to the same place therefore earns nothing.

## How do they cooperate without a leader?

- **Sharing:** a robot sends information only when the expected benefit to the receiver exceeds the communication cost.
- **Trust:** a receiver weighs every message by the sender's track record for that kind of information, the quality and freshness of the evidence, and whether it fits the receiver's own situation. Nothing is accepted blindly.
- **Learning from each other:** a robot can receive a teammate's strategy. It tests the strategy on its own past experience, tries it carefully for a while, and keeps it only if it actually helps. Robots are never forced to become identical.
- **Agreement:** important team facts (e.g., "this vehicle is confirmed") need at least two of the three robots to agree. A robot that is cut off keeps working but cannot overrule the team.

## How do they confirm a vehicle?

Each sighting adds statistical evidence. A classical stopping rule (Wald's sequential test) says when the evidence is strong enough to confirm or reject. If the evidence is still not enough when time runs out, the vehicle is marked **Unverified**, not "false". When more evidence is needed, the system prefers a *different* robot from a *different* angle, because that evidence is more independent.

## What if things go wrong?

- **Lost radio link:** robots keep working with what they know. When they reconnect, they exchange what the other missed and resolve disagreements by evidence, not by "latest message wins".
- **Broken robot:** teammates detect the silence, use extra clues to judge whether it is a dead robot or just out of range, reassign its tasks, and send help if it is safe and useful.

## Do the robots develop their own "language"?

Yes, in a limited and safe sense. A robot can invent short codes for things it says often (e.g., a name for a parking lot) and teaches them by sending the code with the full description the first time. Codes that work for several robots can become official through a team vote. **Emergency messages always use the fixed official language.**

## What will we prove, and how?

We do not claim it works yet. We will test seven hypotheses in a purpose-built simulator, over at least 30 random cities per condition. We compare against simpler established methods and switch off each subsystem in turn to see whether it matters. Results will be reported with proper statistics, including null results. Later, key results will be repeated in ROS 2 and Gazebo.

## What is new?

Every individual technique is established. What is new is putting them together into one consistent, decentralised design, and studying whether robots that learn independently, share selectively and keep their diversity do better as a team. That claim is still to be tested.
