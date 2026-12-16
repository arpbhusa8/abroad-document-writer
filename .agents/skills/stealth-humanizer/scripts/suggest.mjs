// Academic phrase rules adapted from StealthHumanizer lib/local-humanizer.ts (MIT).
// Consume optional commas after word boundaries to avoid duplicate punctuation.
import { readFileSync } from 'node:fs';

const PHRASE_RULES = [
  { pattern: /\bit is important to note that\b/gi, replacements: ['notably', 'it is worth noting', 'the key point is'] },
  { pattern: /\bin conclusion\b,?/gi, replacements: ['to wrap this up,', 'overall,', 'in the end,'] },
  { pattern: /\bfurthermore\b,?/gi, replacements: ['also,', 'just as important,', 'beyond that,'] },
  { pattern: /\bmoreover\b,?/gi, replacements: ['plus,', 'along with that,', 'also,'] },
  { pattern: /\btherefore\b/gi, replacements: ['so', 'as a result', 'that is why'] },
  { pattern: /\bhowever\b/gi, replacements: ['but', 'still', 'even so'] },
  { pattern: /\butilize\b/gi, replacements: ['use'] },
  { pattern: /\bleverage\b/gi, replacements: ['use', 'draw on', 'make use of'] },
  { pattern: /\brobust\b/gi, replacements: ['solid', 'reliable', 'well-tested'] },
  { pattern: /\bseamless\b/gi, replacements: ['smooth', 'low-friction', 'easy to follow'] },
  { pattern: /\bdelve into\b/gi, replacements: ['look at', 'dig into', 'examine'] },
  { pattern: /\btapestry\b/gi, replacements: ['mix', 'pattern', 'set'] },
  { pattern: /\brealm\b/gi, replacements: ['area', 'field', 'space'] },
  { pattern: /\bplays a crucial role\b/gi, replacements: ['matters', 'is central', 'does important work'] },
  { pattern: /\bcomprehensive\b/gi, replacements: ['thorough', 'broad', 'complete'] },
  { pattern: /\bdemonstrates\b/gi, replacements: ['shows', 'makes clear', 'points to'] },
  { pattern: /\bfacilitates\b/gi, replacements: ['helps', 'makes possible', 'supports'] },
  { pattern: /\boptimize\b/gi, replacements: ['improve', 'tune', 'make more efficient'] },
  { pattern: /\binnovative\b/gi, replacements: ['new', 'practical', 'fresh'] },
  { pattern: /\bcutting-edge\b/gi, replacements: ['newer', 'modern', 'current'] },
  { pattern: /\bpivotal\b/gi, replacements: ['key', 'central', 'major'] },
  { pattern: /\bintricate\b/gi, replacements: ['complex', 'detailed', 'involved'] },
  { pattern: /\bmultifaceted\b/gi, replacements: ['complex', 'varied', 'multi-part'] },
  { pattern: /\bsynergy\b/gi, replacements: ['teamwork', 'combined effort', 'collaboration'] },
  { pattern: /\bparadigm shift\b/gi, replacements: ['major change', 'new approach', 'shift in thinking'] },
  { pattern: /\bultimately\b/gi, replacements: ['in the end', 'finally', 'basically'] },
  { pattern: /\bfundamentally\b/gi, replacements: ['basically', 'at its core', 'essentially'] },
  { pattern: /\bunprecedented\b/gi, replacements: ['new', 'never seen before', 'unique'] },
  { pattern: /\btransformative\b/gi, replacements: ['major', 'game-changing', 'impactful'] },
  { pattern: /\bindispensable\b/gi, replacements: ['vital', 'necessary', 'crucial'] },
  { pattern: /\belucidate\b/gi, replacements: ['explain', 'clarify', 'show'] },
  { pattern: /\bunderscore\b/gi, replacements: ['highlight', 'stress', 'show'] },
  { pattern: /\bmeticulous\b/gi, replacements: ['careful', 'detailed', 'thorough'] },
  { pattern: /\bcognizant\b/gi, replacements: ['aware', 'mindful', 'knowing'] },
  // Contraction-bearing correspondence rules — informal registers only.
  // Applied per style so academic/technical text keeps its formal register.
  { pattern: /\bI am writing to follow up on\b/gi, replacements: ["I'm following up on"], styles: ['casual', 'creative', 'humanize', 'stealth', 'professional'] },
  { pattern: /\bI am writing to\b/gi, replacements: ["I'm reaching out to"], styles: ['casual', 'creative', 'humanize', 'stealth', 'professional'] },
  { pattern: /\bwhen you are available\b/gi, replacements: ["when you're free", "when you're available"], styles: ['casual', 'creative', 'humanize', 'stealth', 'professional'] },
  { pattern: /\bdo not hesitate to\b/gi, replacements: ["feel free to", "don't hesitate to"], styles: ['casual', 'creative', 'humanize', 'stealth', 'professional'] },
  { pattern: /\bprevious conversation\b/gi, replacements: ["earlier discussion", "earlier chat"] },
  { pattern: /\bat your earliest convenience\b/gi, replacements: ["as soon as possible", "at your convenience"] },
  // "X is a subset of Y that focuses on Z" — capture bounded to 1–3 words so
  // the subject match cannot swallow preceding clauses ("In modern computing,").
  { pattern: /\b([A-Z][a-zA-Z]*(?:\s+[A-Za-z]+){0,2}) is a subset of ([^,\.]+?) that focuses on\b/gi, replacements: ["As a branch of $2, $1 focuses on"] },
  { pattern: /\bimprove their accuracy over time\b/gi, replacements: ["boost accuracy over time"] },
  { pattern: /\bwithout being programmed to do so\b/gi, replacements: ["without explicit manual coding"] }
];

function hashText(input) {
  let hash = 2166136261;
  for (let i = 0; i < input.length; i++) {
    hash ^= input.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

function pick(values, seed) {
  return values[seed % values.length];
}

function applyPhraseRules(sentence, style, seed) {
  let output = sentence;
  for (const rule of PHRASE_RULES) {
    if (rule.styles && !rule.styles.includes(style)) continue;
    // Pass the replacement as a plain string (not a callback): string
    // replacement interpolates $1/$2 group references, a callback would emit
    // them literally ("As a branch of $2, $1 focuses on ...").
    output = output.replace(rule.pattern, pick(rule.replacements, seed + output.length));
  }
  return output;
}

const parts = JSON.parse(readFileSync(0, 'utf8'));
const suggestions = [];
for (const {part, text} of parts) {
  const suggestion = applyPhraseRules(text, 'academic', hashText(text));
  if (suggestion !== text) suggestions.push({part, suggestion});
}
process.stdout.write(JSON.stringify(suggestions, null, 2) + '\n');
