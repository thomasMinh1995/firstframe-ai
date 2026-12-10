const assert = require('node:assert/strict');
const { landingExample } = require('../app/sampleProject.ts');

assert.ok(landingExample, 'The landing needs the Vải đầu mùa story from the demo');
assert.match(landingExample.idea, /Hai túi vải kéo lệch ghi đông/);
assert.match(landingExample.question, /\?$/);
assert.equal(landingExample.before, 'Mẹ cảm ơn con đã đi mua vải.');
assert.equal(landingExample.after, 'Ngồi xuống ăn với mẹ đi.');
assert.match(landingExample.sceneHeading, /NỘI\./);
assert.equal(landingExample.sceneBlocks[0].kind, 'action');
const mother = landingExample.sceneBlocks.find(block => block.kind === 'dialogue');
assert.equal(mother.speaker, 'MẸ');
assert.equal(mother.text, landingExample.after);
console.log('PASS Vải đầu mùa question, revision and saved scene');
