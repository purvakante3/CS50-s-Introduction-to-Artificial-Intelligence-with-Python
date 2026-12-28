PARSER PROJECT - CORRECTED

1. Open Command Prompt in this folder.
2. Install the requirement:
   pip install -r requirements.txt

3. Run with a sentence:
   python parser.py

   Example:
   Sentence: Holmes sat in the armchair.

4. Or run using a text file:
   python parser.py sentences/1.txt

Notes:
- The two incomplete functions, preprocess() and np_chunk(), are implemented.
- The grammar rules are included so the parser can identify noun phrases and verb phrases.
- TreebankWordTokenizer is used, so you do not need to download NLTK tokenizer data.
