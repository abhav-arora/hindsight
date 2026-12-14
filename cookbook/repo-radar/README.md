# Repo Radar

Newsletter में कोई repo पसंद आया? उसका नाम और उसे इस्तेमाल करने का अपना idea सेव करो। कुछ दिन बाद अपनी shortlist में सवाल पूछ सकते हो। Repo Radar एक Python CLI है जो सीधे Hindsight की REST API इस्तेमाल करता है। Python 3.9+ पर्याप्त है।

## Windows पर चलाएँ

1. Hindsight का server चाहिए। अगर तुम्हारे पास Hindsight Cloud account है, तो PowerShell में endpoint और उसकी API key सेट करो।

   ```powershell
   $env:HINDSIGHT_API_URL = "https://api.hindsight.ai"
   $env:HINDSIGHT_API_KEY = Read-Host "Hindsight Cloud API key"
   ```

   Local setup के लिए Docker Desktop चालू करो। नीचे का command OpenAI को model provider बनाता है। इसके लिए OpenAI API key और उस पर usage billing चाहिए। Ollama जैसे local provider की settings [installation guide](https://hindsight.ai/oss/developer/installation) में हैं।

   ```powershell
   $env:HINDSIGHT_API_LLM_API_KEY = Read-Host "OpenAI API key"
   docker run -d --name hindsight-radar -p 127.0.0.1:8888:8888 -p 127.0.0.1:9999:9999 -e HINDSIGHT_API_LLM_API_KEY -v hindsight-radar-data:/home/hindsight/.pg0 images.hindsight.ai/hindsight:latest
   docker logs -f hindsight-radar
   ```

   Server ready होने पर Ctrl+C से log view बंद करो। Local API का default port 8888 है। अगली बार उसी container को `docker start hindsight-radar` से चला सकते हो।

2. Fork की root से example खोलो और दो notes सेव करो।

   ```powershell
   cd cookbook/repo-radar
   python radar.py save hindsightai/hindsight "Python memory backend. Idea: remember a student's recurring mistakes between revision sessions."
   python radar.py save ollama/ollama "Runs language models locally. Idea: prototype a study assistant on my laptop."
   ```

3. कोई पुरानी बात खोजने के लिए `find` और notes को मिलाकर अगला कदम सुझाने के लिए `ask` इस्तेमाल करो।

   ```powershell
   python radar.py find "What did I save about revision sessions?"
   python radar.py ask "Based on these two repos, suggest a weekend study tool and its first feature."
   ```

## अपना project बनाओ

- **Retain** के लिए `save` एक repo को एक document मानता है। उसी repo पर नया note सेव करने से उसका पुराना note अपडेट होता है।
- **Recall** के लिए `find` relevant facts दिखाता है और जहाँ उपलब्ध हो वहाँ source URL भी देता है।
- **Reflect** के लिए `ask` उन्हीं memories की मदद से सवाल का जवाब बनवाता है।
- अलग shortlist के लिए हर command में नया bank चुनो, जैसे `python radar.py --bank hackathon save owner/repo "My idea"`। उसी shortlist में खोजने के लिए `--bank hackathon find` इस्तेमाल करो।
- इसे **revision coach** बनाने के लिए हर practice attempt को अलग document ID दो और उसमें topic, गलती और correction सेव करो। तब पूछ सकोगे कि किन दो topics को दोबारा पढ़ना चाहिए।
- इसे **project decision log** बनाने के लिए हर decision को अलग document ID दो और उसमें तारीख, फैसला और वजह सेव करो। तब पूछ सकोगे कि टीम ने कोई library क्यों चुनी थी।

[Hindsight API quick start](https://github.com/hindsightai/hindsight#quick-start)
