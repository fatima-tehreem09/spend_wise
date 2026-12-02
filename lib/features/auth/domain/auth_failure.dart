class AuthFailure implements Exception {
  const AuthFailure(this.message, {this.code = 'unknown'});

  final String message;
  final String code;

  @override
  String toString() => message;
}
