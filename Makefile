.PHONY: generate

generate:
	docker run --rm \
		-v ${PWD}:/local openapitools/openapi-generator-cli generate \
		-i /local/openapi/marketplace.yaml \
		-g python-fastapi \
		-o /local/.generated \
		--additional-properties=packageName=api,projectName=marketplace,sourceFolder=
	
	rm -rf app/api/models app/api/apis app/api/impl app/api/__pycache__
	mkdir -p app/api
	mkdir -p app/api/impl
	
	cp -r .generated/api/models app/api/
	cp -r .generated/api/apis app/api/
	
	find app/api -name "*.py" -exec sed -i 's/^from api\./from app.api./g' {} \;
	find app/api -name "*.py" -exec sed -i 's/^import api\./import app.api./g' {} \;
	
	touch app/api/__init__.py
	touch app/api/models/__init__.py
	touch app/api/apis/__init__.py
	touch app/api/impl/__init__.py
	
	sudo rm -rf .generated