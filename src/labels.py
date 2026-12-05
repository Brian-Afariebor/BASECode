from errors import PositionError
from interpreter import Interpreter
from intrinsics import Integer

from regexes import Keyword
from regexes import reference

from states import ThreadId
from token_types import Type


def function(
    thread_id: ThreadId,
    interpreter: Interpreter,
):

    state = interpreter.state

    new_state = state.step_thread(thread_id)

    if new_state is None:

        # TODO - Add error
        return

    function_name_token = state.get_token_at_thread_id(thread_id)

    if function_name_token is None:

        # TODO - Add error
        return

    function_name = function_name_token.value

    thread_position = state.get_thread_position(thread_id)

    if thread_position is None:

        # TODO - Add error
        return

    state.set_variable(
        f"{reference(Keyword.FUNCTION_NAME.value)}{function_name}",
        Integer(thread_position),
    )

    while True:

        next_state = state.step_thread(thread_id)

        if next_state is None:

            # TODO - Make better error
            raise PositionError("Missing next function or main block")

        next_token = state.get_token_at_thread_id(thread_id)

        # NOTE - This should be impossible
        if next_token is None:

            # TODO - Add error
            return

        type = next_token.type

        if type in [Type.FUNCTION, Type.MAIN]:

            # TODO - Implement method
            new_state = state.reverse_thread(thread_id)

            # NOTE - This should be impossible
            if new_state is None:

                # TODO - Add error
                return

            return


def main(
    thread_id: ThreadId,
    interpreter: Interpreter,
):

    state = interpreter.state

    new_state = state.step_thread(thread_id)

    if new_state is None:

        # TODO - Add error
        return

    function_name_token = state.get_token_at_thread_id(thread_id)

    if function_name_token is None:

        # TODO - Add error
        return

    function_name = function_name_token.value

    thread_position = state.get_thread_position(thread_id)

    if thread_position is None:

        # TODO - Add error
        return

    state.set_variable(
        f"{reference(Keyword.MAIN_NAME.value)}{function_name}",
        Integer(thread_position),
    )


def jump(
    thread_id: ThreadId,
    interpreter: Interpreter,
):

    interpreter.step_and_run_thread(thread_id)

    state = interpreter.state

    new_position = state.pop_from_stack()

    if not isinstance(new_position, Integer):

        raise PositionError(f"Invalid jump position '{new_position}'")

    # NOTE - We have to acount for the interpreter auto step
    new_position -= 1

    new_state = state.set_thread_position(thread_id, new_position)

    if new_state is None:

        raise PositionError(f"Invalid jump position '{new_position}'")


def function_return(
    thread_id: ThreadId,
    interpreter: Interpreter,
):

    state = interpreter.state

    return_position = state.pop_from_stack()

    if not isinstance(return_position, Integer):

        raise PositionError(f"Invalid return position '{return_position}'")

    interpreter.step_and_run_thread(thread_id)

    # NOTE - We must account for the interpreter auto step
    return_position -= 1

    new_state = state.set_thread_position(thread_id, return_position)

    if new_state is None:

        raise PositionError(f"Invalid jump position '{return_position}'")


FUNCTION_MAPPINGS = [
    (function, Type.FUNCTION),
    (main, Type.MAIN),
    (jump, Type.JUMP),
    (function_return, Type.RETURN),
]
