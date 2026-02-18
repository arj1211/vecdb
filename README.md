### feature list

- [ ] Add more file types
    - like `json`
- [ ] chunking large files
    - Split big files into paragraphs before indexing
- [ ] show line numbers
    - Track which part of a file matched
- [ ] auto re-index
    - Watch folder for changes with `watchdog`

### tasks
- break indexing and searching into their own modules
- make file loading its own module/helper func
- create ranking function that takes results and sorts&returns based on best match
- wrap in flask
- create streamlit lightweight frontend to use
    - include place to either upload files as docs or copy&paste text content as docs
