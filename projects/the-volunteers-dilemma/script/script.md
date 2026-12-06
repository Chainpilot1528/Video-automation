# Script: Everyone Wants It Done. Nobody Wants to Do It.

Spoken adaptation of the Reckoning Self essay (https://reckoningself.substack.com/p/everyone-wants-it-done-nobody-wants), draft 2 of 2026-12-03 for the owner's approval, about 9 minutes in Paper & Signal. Generated from script/markup.md (which has the editor's module marks) by tools/build_scenes.py. Claims carry [claim:...] markers from research/ledger.json.

## 00 · Cold open: the smoke-filled room (s01-cold-open)

In 1968, two psychologists at Columbia University in New York pumped smoke into a room full of students. [claim:c-smoke-room]

The students were filling in a questionnaire. The smoke kept coming. It got thick enough to make it hard to see the page.

Students who were alone usually got up and reported it. But put a student next to two strangers who calmly kept writing… and most of them just sat there. Coughing. Rubbing their eyes. Writing. [claim:c-smoke-room]

Nobody wanted to be in a burning building. Nobody wanted to be the one who made a fuss.

Everyone wants it done. Nobody wants to do it.

It's the shared fridge. The group project. The broken light on your street. And, as we'll see, a half-second delay that nearly opened a back door into a huge part of the internet. [claim:c-xz-delay]

By the end, you'll see why a group can fail without a single lazy person in it. And why the fix has almost nothing to do with being a better person.

But first, a place you've definitely been: the group chat.

## 01 · The Volunteer's Dilemma (s02-dilemma)

Fourteen friends. One birthday dinner. Someone needs to book the table.

Three days later there are forty-seven messages, nine thumbs-up and zero bookings.

Everybody wants the dinner. Everybody assumes someone will book it.

This has a name. Picture ten people. Something needs to happen that helps all ten, and it only takes one of them to do it.

But that one action costs something. Time, effort, money, a little risk. Or just the awkwardness of going first.

So each person waits. And if everyone waits, everyone loses the thing they all wanted.

In 1985, the sociologist Andreas Diekmann called this the Volunteer's Dilemma. [claim:c-diekmann]

The cruel part is how little it asks for. The group doesn't need everyone. It needs one person.

And that's exactly why nobody goes. So what does that look like on your own street?

## 02 · The streetlight (s03-streetlight)

Here's how it plays out on an ordinary street.

A streetlight goes out. Every family on the street notices. Every one of them wants it fixed.

And every one of them is quietly sure that a neighbour has already called.

Nobody is against the streetlight. There's no argument, no villain, no conflict at all.

It just stays dark.

And here's the strange part. If fixing it needed the whole street, someone would organise a meeting. Because it only needs one call, nobody makes it.

To see why waiting feels so sensible, let's play the game. You're in it.

## 03 · The maths of waiting (s04-maths)

You and a stranger. Something needs doing.

If it gets done, you each get something worth ten points.

Doing it costs whoever does it three points.

And if nobody does it, you each lose eight.

So. Do you act, or do you wait? Decide now, before I tell you what happens.

If you both act, you each end up with seven. Two people did a one-person job.

If only you act, you get seven… and the stranger who did nothing gets the full ten.

And if you both wait, you both get minus eight.

Notice what just happened in your head. You probably thought: I'd act, unless they're going to.

That's the trap. The best outcomes are the two where exactly one of you acts. Game theorists call them equilibria: once one person is acting, neither of you wants to switch. [claim:c-two-equilibria]

Everyone agrees someone should act. The game just doesn't say who.

And the bigger the group, the worse it gets. In the standard model, every extra person makes it a little more likely that nobody acts at all. [claim:c-group-size]

Humans clearly struggle with this. So how do animals manage it without group chats?

## 04 · Nature's version (s05-nature)

In the Kalahari, a meerkat climbs to the top of a bush and stops eating. [claim:c-meerkat-sentinel]

While the rest of the group digs for food, it watches the sky for eagles. If one appears, it barks, and everyone runs.

One animal pays. Everyone benefits. The Volunteer's Dilemma, with fur.

Biologists use the same maths for animals that give alarm calls, and even for microbes that make costly chemicals the whole colony shares. [claim:c-archetti-nature]

But don't hand the meerkat a medal yet.

Researchers found that the guards tend to be the ones who've already eaten. And the guard on the high perch may be the first to see danger… and the first one down the hole. [claim:c-selfish-sentinel]

So nature doesn't run on pure sacrifice either. Somebody volunteers when volunteering costs them a little less.

Now give the same problem to billions of people. Remember that half-second delay?

## 05 · The internet's version (s06-internet)

What do your banking app and your weather app have in common?

Both are built partly from free code that strangers wrote and gave away. Millions of companies use it. Often, a handful of people keep it running.

One of those pieces is a small compression tool called xz Utils. For years, one man looked after it, as an unpaid hobby project. [claim:c-xz]

In 2021, a helpful new contributor called "Jia Tan" started sending in patches. Then other accounts, probably fakes, began complaining on the project's mailing list that updates were too slow, and that the maintainer should hand over control. [claim:c-xz-pressure]

The maintainer wrote back that his capacity was limited, and reminded them it was an unpaid hobby project. By the end of 2022, "Jia Tan" was trusted with the code. [claim:c-collin-capacity]

In 2024, a backdoor turned up in xz, built to break into the SSH servers people use to log in to computers remotely. It was caught by one engineer, Andres Freund, who noticed his logins were eating too much processing power. When he timed them, they were about half a second slow. So he went digging, and found it before most people had ever installed it. [claim:c-xz] [claim:c-xz-delay]

A huge part of the internet's security came down to one tired volunteer… and one curious one.

And it wasn't the first time. In 2014, the Heartbleed bug was found in OpenSSL, the most popular open-source code for encrypting web traffic. It had been hiding there for two years. OpenSSL had four core developers. [claim:c-heartbleed] [claim:c-openssl-team]

The benefit is spread across everyone. The cost lands on a few.

So if waiting is this rational… why does anyone ever step up?

## 06 · Why anyone volunteers (s07-why-volunteer)

The answer isn't better people. It's a better game. There are four ways to change it.

One: make the cost of doing nothing impossible to ignore. When everyone can see what they lose if nobody acts, more people act. [claim:c-cost-of-inaction]

Two: talk. A group that agrees out loud who's doing it isn't playing a guessing game any more.

Three: name the person. First-aid instructors teach this exact trick. Don't shout "someone call an ambulance". Point at one person: "You, in the red jacket. Call." [claim:c-point-at-one]

Four: make it count. Thanks, reputation, a reward. Small things that make going first a little less lonely.

Notice what none of these do. None of them ask anyone to be a better person. They change the game.

So when a group fails, have we been blaming the wrong thing?

## 07 · It isn't that nobody cares (s08-not-apathy)

So who's to blame when something shared falls apart? We usually reach for the easy answer. People are lazy. People are selfish. Nobody cares any more.

Game theory asks a better question: what made waiting the sensible choice for each person?

That doesn't let anyone off the hook. It just shows that the cost of a shared goal is almost never shared evenly.

Wanting the same outcome is not the same as having the same reason to make it happen.

Which brings us back to the ten people, and the one who finally stands up.

## 08 · The one who steps forward (s09-steps-forward)

Eventually, someone moves.

Not always the strongest, or the smartest, or the kindest. Just the one who accepted a cost the others were avoiding.

We celebrate people like that. And we should.

But look how many groups quietly run on them. The colleague who always fixes the printer. The friend who always books the table. The volunteer nobody has thanked.

And when that person leaves, everything they were holding up goes with them.

Maybe the greatest weakness of a group isn't that nobody cares.

It's that everyone is waiting for someone else to prove that they do.

Right now, a lot of people are watching this and thinking of someone. Send this to the one you're thinking of.

## Source and visual notes

Sources: research/ledger.json. Pictures: assets/sources.json (public domain / CC0). Visual plan: prototype/visual-plan.md, then the beat sheet.
