import { readFileSync } from 'node:fs';
import ts from 'typescript';

// D-574: submitTurn and serverRecovery live in the useTurnSend hook (src/pages/game/use-turn-send.ts), written exactly as they were in
// GameBrowser. Harnesses run them as written, with the hook's free names supplied by their env.
const hookSource = readFileSync(new URL('../../src/pages/game/use-turn-send.ts', import.meta.url), 'utf8');
const hookAst = ts.createSourceFile('use-turn-send.ts', hookSource, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
const hookFunction = hookAst.statements.find((n) => ts.isFunctionDeclaration(n) && n.name?.text === 'useTurnSend');
if (!hookFunction) throw new Error('useTurnSend is missing from use-turn-send.ts');

/** The text of a closure declared directly in the useTurnSend body, e.g. 'submitTurn' or 'serverRecovery'. */
export function turnSendDeclaration(name) {
  const statement = hookFunction.body.statements.find((n) => ts.isVariableStatement(n)
    && n.declarationList.declarations.some((d) => d.name.getText(hookAst) === name));
  if (!statement) throw new Error(`${name} is missing from useTurnSend`);
  return statement.getText(hookAst);
}

/** The whole text of the hook, for source-shape assertions. */
export const turnSendSource = hookSource;

/** The hook's syntax tree and function node, for harnesses that search inside the closures. */
export { hookAst as turnSendAst, hookFunction as turnSendFunction };
