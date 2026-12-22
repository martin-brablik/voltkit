// Voltkit: give every player one FTB Quests book the first time they join a world.
// The quests are only a light guide (see tools/gen_quests.py); the book can be crafted again
// or skipped entirely - the quest button in the inventory opens the same screen.

PlayerEvents.loggedIn(event => {
  if (!Platform.isLoaded('ftbquests')) return
  let player = event.player
  if (player.stages.has('voltkit_quest_book')) return
  player.stages.add('voltkit_quest_book')
  player.give('ftbquests:book')
})
