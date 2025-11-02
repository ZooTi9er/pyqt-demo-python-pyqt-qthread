# output_redirect.py 类关系图

```mermaid
classDiagram
    class QThread {
        <<abstract>>
    }
    class QApplication
    class QSplitter
    class QTextEdit
    class Pipe
    class Process

    class PipeOutput {
        + pipe: Pipe
        + write(s)
        + flush()
    }

    class TextEditDispatcher {
        + connections: list
        + add_connection(widget, pipe)
        + run()
    }

    TextEditDispatcher --|> QThread
    TextEditDispatcher "1" -- "*" QTextEdit : uses
    TextEditDispatcher "1" -- "*" Pipe : uses
    PipeOutput "1" -- "1" Pipe : redirects_to
    Process "1" -- "1" Pipe : sends_to
    QApplication "1" -- "1" QSplitter : manages
    QSplitter "1" -- "*" QTextEdit : contains