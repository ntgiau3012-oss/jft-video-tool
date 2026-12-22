// npm run hear -- <slug>
import {python, requirePython, run} from './lib.mjs';

requirePython();
process.stdout.write(run(python, ['scripts/hear.py', process.argv[2]]));
