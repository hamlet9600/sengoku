#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: delres.cgi
#	Description:
#		レス削除・アクセス制限のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#	2004/04/01		1.31.0000		アクセス制限処理を追加
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード

require 'cgi-lib.pl';
require 'filerw.pl';
require 'cookie.pl';
require 'message.pl';
require 'mente.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);
@targs = split("\0", $inpt{'targ'});

# 共通チェック
&CheckValid(1);

if($inpt{'submtype'} eq 'delres'){
	# レス削除実行
	foreach $targ (@targs){
		# レスIDとサブIDの分離
		($mj, $mn) = split("\_", $targ);
		# 親レスの場合、すべての子レスを含む
		if($mn == 0){ $mn = ''; }
		@filt = ($mj, $mn, '','','','','','','','');
		&FilterDelete('dat/log.cgi', \@filt);
	}
	$cnt = $#targs + 1;

	# メッセージ表示
	&ShowMessage('レス削除完了', "<em>$cnt件<\/em>のデータを削除しました。", 'index.cgi');

}else{
	# アクセス制限
	foreach $targ (@targs){
		# レスIDとサブIDの分離
		($mj, $mn) = split("\_", $targ);
		# 該当レスの取得
		@filt = ($mj, $mn, '','','','','','','','');
		@reslst = &FilterRecord('dat/log.cgi', \@filt);
		# IP
		@resdat = split("\t", $reslst[0]);
		($ip = $resdat[10]) =~ s/(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})/$1\.$2\.$3/g;
		# ロックリスト追加
		&AddRecord('dat/lock.cgi', $ip . "\n");
	}
	$cnt = $#targs + 1;

	# メッセージ表示
	&ShowMessage('アクセス制限完了', "<em>$cnt件<\/em>の発言者をアクセス制限しました。", 'index.cgi');

}

exit;


