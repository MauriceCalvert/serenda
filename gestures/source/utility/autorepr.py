from dataclasses import dataclass, fields

@dataclass
class AutoRepr:

    def __repr__(self):
        try:
            attributes = []
            for f in fields(self):
                try:
                    value = repr(getattr(self, f.name))
                    attributes.append(f"{f.name}={value}")
                except Exception as e:
                    attributes.append(f"{f.name}=<error: {e}>")
            return f"{self.__class__.__name__}({', '.join(attributes)})"
        except Exception as e:
            # Catch any high-level errors in the process
            return f"{self.__class__.__name__}(error generating repr: {e})"
# # Example usage:
# @dataclass
# class Person(AutoRepr):
#     name: str
#     age: int
#     job: str
#
# # Test it
# person = Person(name="Alice", age=30, job="Engineer")
# print(person)
