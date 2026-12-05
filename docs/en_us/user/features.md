# Features

[简体中文](../../zh_cn/用户文档/功能介绍.md)

## Startup tasks

- Use this task to launch the game, claim login rewards, and get ready for the other tasks.
- Put it first in your task list.
- The server switcher only works within your current region. To use a different region or account, use separate emulator instances.

## Auto Expedition

- With Expedition Waiting off, MRA collects completed expeditions and dispatches fleets once.
- With Expedition Waiting on, MRA keeps collecting and dispatching expeditions until the program is closed.
- You can use scheduled execution to collect expeditions at specific times.

## Auto Campaign

- Set up the fleet before starting.
- With the option to use all campaign attempts off, MRA follows the configured repeat count. With it on, MRA runs until no attempts remain.

## Auto Exercise

- MRA fights the first official exercise fleet without refreshing. For the other opponents, it follows your selected refresh strategy.
- Set up the fleet before starting.

## Auto Sortie

- Supports regular maps in Chapters 1–9. Set up your fleet before starting.
- Select a chapter and map number to navigate there automatically. Select `当前` (Current) or `上次` (Last used) to leave navigation to you.
- Select the last battle node you want to fight. Hover over the question marks next to the options to see how to configure individual nodes.
- Before enabling automatic dismantling, lock every ship you want to keep.
- This task also collects and dispatches expeditions automatically.

## 1-1 farming without resource cost (the old steel-farming method)

- MRA automatically fills the fleet with recently acquired ships. Do not combine this with a different fleet setup.
- Before enabling automatic dismantling, lock every ship you want to keep.
- This task also collects and dispatches expeditions automatically.

## Auto Decisive Battle

- Unlock the adjutant `奇尔沙治` (Kearsarge) before starting.
- In the ship selection, choose only 6-cost large ships. Fill the medium slots with 5-cost ships first and use 4-cost ships to fill the remaining slots. For small ships, take one 4-cost submarine and use remodeled submarines for the rest.
- If you take more than three 4-cost ships in total, include one 2- or 3-cost medium ship.
- If your current lineup does not meet these requirements, select the ships manually, enter the battle, then retreat. The next run reuses that selection as long as you do not change it.
- The two starting-ship options for the first stage tell MRA which ships to reroll for. If a particular 6-cost submarine takes too long to appear, use the default selection or choose a 4-cost submarine. Do not select the same ship in both slots.
- If the second stage has a configured starting ship that was not recruited in the first stage, MRA rerolls for it when the second stage starts. This does not apply when resuming partway through the stage.
- The task uses quick repairs automatically. Stock up on quick-repair kits before starting.
- Avoid stopping partway through a stage: the next run may get stuck. If you need to stop, wait until MRA has defeated the boss and claimed the ship reward, or finish those steps manually. The next run can then continue with Stage 2 or Stage 3.

See [Decisive Battle settings (Chinese)](../../zh_cn/用户文档/刷决战.md) for task-specific details.

## Auto Construction

- Make sure you have enough resources and items for the recipe you selected.
- Presets use resource amounts from common construction recipes. `沿用上次` (Reuse last) uses the amounts from your previous construction.
- The repeat count sets the number of builds. Without quick-construction tools enabled, MRA can only fill empty slots.
- If both `造满空位` (Fill empty slots) and `使用快建工具` (Use quick-construction tools) are on, MRA chooses one to run according to the current state. Enabling batch construction disables `造满空位`.
- MRA collects all completed ships automatically.

See [Construction settings (Chinese)](../../zh_cn/用户文档/造船.md).

## Shutdown tasks

- Use this task to repair ships, claim mission rewards, or dismantle ships after other tasks are finished.
- Put it at the end of the task list, or at least after all battle tasks.

## Event map leveling

- Supports regular event maps, `立体强袭` events, and the `舰队问答` quiz.
- For regular events, hover over the question mark next to `自定义导航` (Custom navigation) for instructions. If you do not use it, start at the screen with the preparation button (`出击准备`), before pressing that button.
- For `立体强袭`, start on the emergency screen (`紧急情况`). For `舰队问答`, start on the quiz screen.
- Most other options work the same way as in Auto Sortie.

See [Event maps (Chinese)](../../zh_cn/用户文档/刷活动.md) and [Custom navigation (Chinese)](../../zh_cn/用户文档/自定义导航.md).
