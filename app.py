import os

os.environ['OPENBLAS_NUM_THREADS'] = '1'

from flask import Flask, request, jsonify, render_template, redirect, url_for

from flasgger import Swagger

try:
    import simplejson as json
except ImportError:
    import json
try:
    from http import HTTPStatus
except ImportError:
    import httplib as HTTPStatus

import yake

project_root = os.path.dirname(os.path.realpath('__file__'))
template_path = os.path.join(project_root, 'app/templates')
static_path = os.path.join(project_root, 'app/static')
app = Flask(__name__, template_folder=template_path, static_folder=static_path)


@app.route('/',methods=['GET'])
def default():
    return "Make a POST request with the JSON object to extract the keywords."
    
    
@app.route('/', methods=['POST'])

def index():
   
    try:
        assert request.json["text"] , "Invalid text"
        assert len(request.json["language"]) == 2, "Invalid language code"
        assert int(request.json["max_ngram_size"]) , "Invalid max_ngram_size"
        assert int(request.json["number_of_keywords"]) , "Invalid number_of_keywords"

        text = request.json["text"]
        language = request.json["language"]
        max_ngram_size = int(request.json["max_ngram_size"])
        number_of_keywords = int(request.json["number_of_keywords"])

        my_yake = yake.KeywordExtractor(lan=language,
                                    n=max_ngram_size,
                                    top=number_of_keywords,
                                    dedupLim=0.8,
                                    windowsSize=2
                                    )

        keywords = my_yake.extract_keywords(text)
        result  = [{"score":x[1] ,"keyword":x[0]} for x in keywords]
    
        return jsonify(result), HTTPStatus.OK
    except IOError as e:
        return jsonify("Language not supported"), HTTPStatus.BAD_REQUEST
    except Exception as e:
        return jsonify(str(e)), HTTPStatus.BAD_REQUEST

if __name__ == '__main__':
   app.run(debug=False, host='0.0.0.0')
